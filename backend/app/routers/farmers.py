from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import require_role
from app.models import FarmerProfile, Order, Product, Review, User
from app.schemas.profile import (
    FarmerDashboardStats,
    FarmerProfileOut,
    FarmerProfileUpdate,
    PublicFarmerOut,
)
from app.services.serializers import serialize_farmer_profile
from app.utils.file_storage import save_public_image


router = APIRouter(prefix="/farmers", tags=["Farmers"])


@router.get("/public", response_model=List[PublicFarmerOut])
def list_verified_farmers(
    state: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = (
        select(FarmerProfile)
        .join(User, FarmerProfile.user_id == User.id)
        .options(joinedload(FarmerProfile.user))
        .where(
            FarmerProfile.is_verified.is_(True),
            FarmerProfile.verification_status == "approved",
            User.is_active.is_(True),
            User.is_suspended.is_(False),
        )
    )
    if state:
        stmt = stmt.where(FarmerProfile.state.ilike(f"%{state.strip()}%"))
    if district:
        stmt = stmt.where(FarmerProfile.district.ilike(f"%{district.strip()}%"))
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            User.full_name.ilike(term)
            | FarmerProfile.village.ilike(term)
            | FarmerProfile.district.ilike(term)
            | FarmerProfile.state.ilike(term)
        )
    stmt = stmt.order_by(FarmerProfile.average_rating.desc(), FarmerProfile.created_at.desc()).limit(limit)
    profiles = db.scalars(stmt).all()

    if not profiles:
        return []

    farmer_ids = [fp.user_id for fp in profiles]
    counts_rows = db.execute(
        select(Product.farmer_id, func.count(Product.id))
        .where(
            Product.farmer_id.in_(farmer_ids),
            Product.is_active.is_(True),
            Product.availability_status == "available",
        )
        .group_by(Product.farmer_id)
    ).all()
    counts_map = {row[0]: int(row[1]) for row in counts_rows}

    return [
        PublicFarmerOut(
            user_id=fp.user_id,
            full_name=fp.user.full_name,
            state=fp.state,
            district=fp.district,
            village=fp.village,
            profile_image_url=fp.profile_image_url,
            bio=fp.bio,
            is_verified=fp.is_verified,
            verification_status=fp.verification_status,
            average_rating=float(fp.average_rating or 0),
            total_reviews=fp.total_reviews,
            available_products_count=counts_map.get(fp.user_id, 0),
        )
        for fp in profiles
    ]


@router.get("/public/{farmer_user_id}", response_model=PublicFarmerOut)
def get_public_farmer(farmer_user_id: int, db: Session = Depends(get_db)):
    fp = db.scalar(
        select(FarmerProfile)
        .join(User, FarmerProfile.user_id == User.id)
        .options(joinedload(FarmerProfile.user))
        .where(
            FarmerProfile.user_id == farmer_user_id,
            User.is_active.is_(True),
            User.is_suspended.is_(False),
        )
    )
    if not fp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer not found.")

    products_count = db.scalar(
        select(func.count(Product.id)).where(
            Product.farmer_id == fp.user_id,
            Product.is_active.is_(True),
            Product.availability_status == "available",
        )
    ) or 0

    return PublicFarmerOut(
        user_id=fp.user_id,
        full_name=fp.user.full_name,
        state=fp.state,
        district=fp.district,
        village=fp.village,
        profile_image_url=fp.profile_image_url,
        bio=fp.bio,
        is_verified=fp.is_verified,
        verification_status=fp.verification_status,
        average_rating=float(fp.average_rating or 0),
        total_reviews=fp.total_reviews,
        available_products_count=int(products_count),
    )


@router.get("/me/profile", response_model=FarmerProfileOut)
def get_my_farmer_profile(
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == current_user.id))
    if not fp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer profile not found.")
    return serialize_farmer_profile(current_user, fp)


@router.put("/me/profile", response_model=FarmerProfileOut)
def update_my_farmer_profile(
    payload: FarmerProfileUpdate,
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == current_user.id))
    if not fp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer profile not found.")

    if payload.mobile_number and payload.mobile_number != current_user.mobile_number:
        existing_mobile = db.scalar(
            select(User).where(User.mobile_number == payload.mobile_number, User.id != current_user.id)
        )
        if existing_mobile:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This mobile number is already registered to another account.",
            )
        current_user.mobile_number = payload.mobile_number.strip()

    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.state is not None:
        fp.state = payload.state.strip()
    if payload.district is not None:
        fp.district = payload.district.strip()
    if payload.village is not None:
        fp.village = payload.village.strip()
    if payload.farm_address is not None:
        fp.farm_address = payload.farm_address.strip()
    if payload.bio is not None:
        fp.bio = payload.bio.strip()

    db.commit()
    db.refresh(current_user)
    db.refresh(fp)
    return serialize_farmer_profile(current_user, fp)


@router.post("/me/profile/photo", response_model=FarmerProfileOut)
async def upload_my_farmer_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == current_user.id))
    if not fp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer profile not found.")
    fp.profile_image_url = await save_public_image(file, "farmer_profiles")
    db.commit()
    db.refresh(fp)
    return serialize_farmer_profile(current_user, fp)


@router.get("/me/dashboard", response_model=FarmerDashboardStats)
def get_farmer_dashboard_stats(
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == current_user.id))
    if not fp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer profile not found.")

    total_products = db.scalar(
        select(func.count(Product.id)).where(
            Product.farmer_id == current_user.id,
            Product.is_active.is_(True),
        )
    ) or 0
    available_products = db.scalar(
        select(func.count(Product.id)).where(
            Product.farmer_id == current_user.id,
            Product.is_active.is_(True),
            Product.availability_status == "available",
            Product.available_quantity > 0,
        )
    ) or 0

    pending_orders = db.scalar(
        select(func.count(Order.id)).where(
            Order.farmer_id == current_user.id,
            Order.status == "pending",
        )
    ) or 0
    accepted_orders = db.scalar(
        select(func.count(Order.id)).where(
            Order.farmer_id == current_user.id,
            Order.status.in_(["accepted", "processing", "shipped"]),
        )
    ) or 0
    completed_orders = db.scalar(
        select(func.count(Order.id)).where(
            Order.farmer_id == current_user.id,
            Order.status == "delivered",
        )
    ) or 0
    total_sales = db.scalar(
        select(func.coalesce(func.sum(Order.total_amount), 0)).where(
            Order.farmer_id == current_user.id,
            Order.status == "delivered",
        )
    ) or 0

    return FarmerDashboardStats(
        total_products=int(total_products),
        available_products=int(available_products),
        pending_orders=int(pending_orders),
        accepted_orders=int(accepted_orders),
        completed_orders=int(completed_orders),
        total_sales=float(total_sales),
        verification_status=fp.verification_status,
        is_verified=fp.is_verified,
    )
