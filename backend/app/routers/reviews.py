from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import get_current_user, require_role
from app.models import FarmerProfile, Order, OrderItem, Product, Review, User
from app.schemas.common import MessageResponse
from app.schemas.interaction import RatingStatsOut, ReviewCreate, ReviewOut, ReviewUpdate
from app.services.notifications import create_notification
from app.services.serializers import serialize_review


router = APIRouter(prefix="/reviews", tags=["Ratings & Reviews"])


def recalculate_farmer_rating(db: Session, farmer_id: int) -> None:
    fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == farmer_id))
    if not fp:
        return
    avg_val, count_val = db.execute(
        select(
            func.coalesce(func.avg(Review.rating), 0),
            func.count(Review.id),
        ).where(Review.farmer_id == farmer_id, Review.is_active.is_(True))
    ).one()
    fp.average_rating = round(float(avg_val or 0), 2)
    fp.total_reviews = int(count_val or 0)


def _compute_rating_stats(reviews: List[Review]) -> RatingStatsOut:
    dist = {str(i): 0 for i in range(1, 6)}
    if not reviews:
        return RatingStatsOut(average_rating=0.0, total_reviews=0, distribution=dist)
    total = 0
    for r in reviews:
        total += r.rating
        dist[str(r.rating)] = dist.get(str(r.rating), 0) + 1
    return RatingStatsOut(
        average_rating=round(total / len(reviews), 2),
        total_reviews=len(reviews),
        distribution=dist,
    )


@router.get("/product/{product_id}")
def get_product_reviews(product_id: int, db: Session = Depends(get_db)):
    reviews = (
        db.scalars(
            select(Review)
            .options(
                joinedload(Review.customer),
                joinedload(Review.farmer),
                joinedload(Review.product),
            )
            .where(Review.product_id == product_id, Review.is_active.is_(True))
            .order_by(Review.created_at.desc())
        )
        .unique()
        .all()
    )
    return {
        "stats": _compute_rating_stats(reviews),
        "reviews": [serialize_review(r) for r in reviews],
    }


@router.get("/farmer/{farmer_id}")
def get_farmer_reviews(farmer_id: int, db: Session = Depends(get_db)):
    reviews = (
        db.scalars(
            select(Review)
            .options(
                joinedload(Review.customer),
                joinedload(Review.farmer),
                joinedload(Review.product),
            )
            .where(Review.farmer_id == farmer_id, Review.is_active.is_(True))
            .order_by(Review.created_at.desc())
        )
        .unique()
        .all()
    )
    return {
        "stats": _compute_rating_stats(reviews),
        "reviews": [serialize_review(r) for r in reviews],
    }


@router.get("/eligible")
def get_eligible_purchases_to_review(
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    delivered_orders = (
        db.scalars(
            select(Order)
            .options(joinedload(Order.items), joinedload(Order.farmer))
            .where(Order.customer_id == current_user.id, Order.status == "delivered")
            .order_by(Order.created_at.desc())
        )
        .unique()
        .all()
    )

    existing_keys = set(
        db.execute(
            select(Review.order_id, Review.product_id).where(Review.customer_id == current_user.id)
        ).all()
    )

    eligible = []
    for order in delivered_orders:
        for item in order.items:
            if (order.id, item.product_id) not in existing_keys:
                eligible.append(
                    {
                        "order_id": order.id,
                        "order_number": order.order_number,
                        "product_id": item.product_id,
                        "product_name": item.product_name_snapshot,
                        "farmer_id": order.farmer_id,
                        "farmer_name": order.farmer.full_name if order.farmer else "",
                        "delivered_at": order.updated_at,
                    }
                )
    return eligible


@router.get("/mine", response_model=List[ReviewOut])
def list_my_reviews(
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    reviews = (
        db.scalars(
            select(Review)
            .options(
                joinedload(Review.customer),
                joinedload(Review.farmer),
                joinedload(Review.product),
            )
            .where(Review.customer_id == current_user.id, Review.is_active.is_(True))
            .order_by(Review.created_at.desc())
        )
        .unique()
        .all()
    )
    return [serialize_review(r) for r in reviews]


@router.post("", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
def create_review(
    payload: ReviewCreate,
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    order = db.scalar(
        select(Order).options(joinedload(Order.items)).where(Order.id == payload.order_id)
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    if order.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your order.")
    if order.status != "delivered":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You can only review products after the order is delivered.",
        )

    order_item = next((i for i in order.items if i.product_id == payload.product_id), None)
    if not order_item:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This product was not part of the selected order.",
        )

    review = Review(
        order_id=order.id,
        order_item_id=order_item.id,
        customer_id=current_user.id,
        farmer_id=order.farmer_id,
        product_id=payload.product_id,
        rating=payload.rating,
        description=payload.description.strip(),
        is_active=True,
    )
    db.add(review)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already submitted a review for this purchase.",
        )

    recalculate_farmer_rating(db, order.farmer_id)
    create_notification(
        db,
        user_id=order.farmer_id,
        notif_type="new_review",
        title="New Product Review",
        message=f"{current_user.full_name} rated '{order_item.product_name_snapshot}' {payload.rating}/5 stars.",
        link_url="/farmer/profile",
    )
    db.commit()

    created = db.scalar(
        select(Review)
        .options(
            joinedload(Review.customer),
            joinedload(Review.farmer),
            joinedload(Review.product),
        )
        .where(Review.id == review.id)
    )
    return serialize_review(created)


@router.put("/{review_id}", response_model=ReviewOut)
def update_review(
    review_id: int,
    payload: ReviewUpdate,
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    review = db.scalar(
        select(Review)
        .options(
            joinedload(Review.customer),
            joinedload(Review.farmer),
            joinedload(Review.product),
        )
        .where(Review.id == review_id, Review.is_active.is_(True))
    )
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found.")
    if review.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own review.")

    if payload.rating is not None:
        review.rating = payload.rating
    if payload.description is not None:
        review.description = payload.description.strip()

    db.flush()
    recalculate_farmer_rating(db, review.farmer_id)
    db.commit()
    db.refresh(review)
    return serialize_review(review)


@router.delete("/{review_id}", response_model=MessageResponse)
def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    review = db.scalar(select(Review).where(Review.id == review_id, Review.is_active.is_(True)))
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found.")
    if current_user.role != "admin" and review.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this review.")

    review.is_active = False
    db.flush()
    recalculate_farmer_rating(db, review.farmer_id)
    db.commit()
    return MessageResponse(message="Review removed successfully.")
