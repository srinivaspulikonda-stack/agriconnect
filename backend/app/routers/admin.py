from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import require_role
from app.models import (
    CommunityPost,
    CustomerProfile,
    FarmerProfile,
    FarmerVerification,
    Order,
    OrderItem,
    OrderStatusHistory,
    PostComment,
    Product,
    Report,
    Review,
    User,
)
from app.routers.reviews import recalculate_farmer_rating
from app.schemas.common import MessageResponse
from app.schemas.community import CommunityPostOut, ReportOut, ReportResolveRequest
from app.schemas.interaction import AdminDashboardStats, ReviewOut
from app.schemas.order import OrderOut
from app.schemas.product import ProductOut
from app.schemas.profile import VerificationDecisionRequest, VerificationOut
from app.services.notifications import create_notification
from app.services.serializers import (
    serialize_order,
    serialize_post,
    serialize_product,
    serialize_review,
    serialize_verification,
)


router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
    dependencies=[Depends(require_role("admin"))],
)


class AccountStatusUpdate(BaseModel):
    is_suspended: bool
    reason: Optional[str] = None


@router.get("/stats", response_model=AdminDashboardStats)
def get_admin_stats(db: Session = Depends(get_db)):
    total_farmers = db.scalar(select(func.count(User.id)).where(User.role == "farmer")) or 0
    verified_farmers = db.scalar(
        select(func.count(FarmerProfile.id)).where(FarmerProfile.is_verified.is_(True))
    ) or 0
    pending_verifications = db.scalar(
        select(func.count(FarmerVerification.id)).where(FarmerVerification.status == "pending")
    ) or 0
    total_customers = db.scalar(select(func.count(User.id)).where(User.role == "customer")) or 0
    total_products = db.scalar(select(func.count(Product.id)).where(Product.is_active.is_(True))) or 0
    total_orders = db.scalar(select(func.count(Order.id))) or 0
    completed_orders = db.scalar(select(func.count(Order.id)).where(Order.status == "delivered")) or 0
    reported_posts = db.scalar(
        select(func.count(func.distinct(Report.target_id))).where(
            Report.target_type == "community_post",
            Report.status == "pending",
        )
    ) or 0
    pending_reports = db.scalar(
        select(func.count(Report.id)).where(Report.status == "pending")
    ) or 0

    return AdminDashboardStats(
        total_farmers=int(total_farmers),
        verified_farmers=int(verified_farmers),
        pending_verifications=int(pending_verifications),
        total_customers=int(total_customers),
        total_products=int(total_products),
        total_orders=int(total_orders),
        completed_orders=int(completed_orders),
        reported_posts=int(reported_posts),
        pending_reports=int(pending_reports),
    )


@router.get("/verifications", response_model=List[VerificationOut])
def list_verification_requests(
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = (
        select(FarmerVerification)
        .join(FarmerProfile, FarmerVerification.farmer_profile_id == FarmerProfile.id)
        .join(User, FarmerProfile.user_id == User.id)
        .options(joinedload(FarmerVerification.farmer_profile).joinedload(FarmerProfile.user))
    )
    if status_filter:
        stmt = stmt.where(FarmerVerification.status == status_filter)
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                FarmerVerification.farmer_name.ilike(term),
                FarmerVerification.district.ilike(term),
                FarmerVerification.village.ilike(term),
                User.email.ilike(term),
            )
        )
    records = db.scalars(stmt.order_by(FarmerVerification.submitted_at.desc())).unique().all()
    return [serialize_verification(v.farmer_profile, v) for v in records]


@router.patch("/verifications/{verification_id}/decision", response_model=VerificationOut)
def decide_verification(
    verification_id: int,
    payload: VerificationDecisionRequest,
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    verification = db.scalar(
        select(FarmerVerification)
        .options(joinedload(FarmerVerification.farmer_profile).joinedload(FarmerProfile.user))
        .where(FarmerVerification.id == verification_id)
    )
    if not verification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verification request not found.")

    fp = verification.farmer_profile
    now = datetime.now(timezone.utc)

    if payload.action == "approve":
        verification.status = "approved"
        verification.rejection_reason = None
        verification.admin_notes = payload.admin_notes
        verification.reviewed_by = current_admin.id
        verification.reviewed_at = now
        fp.verification_status = "approved"
        fp.is_verified = True

        create_notification(
            db,
            user_id=fp.user_id,
            notif_type="verification_approved",
            title="Farmer Verification Approved!",
            message="Congratulations! Your farmer account is now verified. You can now publish agricultural products.",
            link_url="/farmer/add-product",
        )
    else:
        if not payload.rejection_reason or not payload.rejection_reason.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please provide a rejection reason so the farmer can correct and resubmit.",
            )
        verification.status = "rejected"
        verification.rejection_reason = payload.rejection_reason.strip()
        verification.admin_notes = payload.admin_notes
        verification.reviewed_by = current_admin.id
        verification.reviewed_at = now
        fp.verification_status = "rejected"
        fp.is_verified = False

        create_notification(
            db,
            user_id=fp.user_id,
            notif_type="verification_rejected",
            title="Verification Update Required",
            message=f"Your verification request needs corrections: {verification.rejection_reason}",
            link_url="/farmer/verification",
        )

    db.commit()
    db.refresh(fp)
    db.refresh(verification)
    return serialize_verification(fp, verification)


@router.get("/farmers")
def list_all_farmers(
    search: Optional[str] = Query(None),
    verification_status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = (
        select(User)
        .join(FarmerProfile, FarmerProfile.user_id == User.id)
        .options(joinedload(User.farmer_profile).joinedload(FarmerProfile.verification))
        .where(User.role == "farmer")
    )
    if verification_status:
        stmt = stmt.where(FarmerProfile.verification_status == verification_status)
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                User.full_name.ilike(term),
                User.email.ilike(term),
                User.mobile_number.ilike(term),
                FarmerProfile.district.ilike(term),
                FarmerProfile.state.ilike(term),
            )
        )
    farmers = db.scalars(stmt.order_by(User.created_at.desc())).unique().all()
    return [
        {
            "id": f.id,
            "full_name": f.full_name,
            "email": f.email,
            "mobile_number": f.mobile_number,
            "is_active": f.is_active,
            "is_suspended": f.is_suspended,
            "state": f.farmer_profile.state,
            "district": f.farmer_profile.district,
            "village": f.farmer_profile.village,
            "farm_address": f.farmer_profile.farm_address,
            "verification_status": f.farmer_profile.verification_status,
            "is_verified": f.farmer_profile.is_verified,
            "verification_id": f.farmer_profile.verification.id if f.farmer_profile.verification else None,
            "average_rating": float(f.farmer_profile.average_rating or 0),
            "total_reviews": f.farmer_profile.total_reviews,
            "created_at": f.created_at,
        }
        for f in farmers
    ]


@router.get("/customers")
def list_all_customers(
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = (
        select(User)
        .join(CustomerProfile, CustomerProfile.user_id == User.id)
        .options(joinedload(User.customer_profile))
        .where(User.role == "customer")
    )
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                User.full_name.ilike(term),
                User.email.ilike(term),
                User.mobile_number.ilike(term),
                CustomerProfile.district.ilike(term),
                CustomerProfile.state.ilike(term),
            )
        )
    customers = db.scalars(stmt.order_by(User.created_at.desc())).unique().all()
    return [
        {
            "id": c.id,
            "full_name": c.full_name,
            "email": c.email,
            "mobile_number": c.mobile_number,
            "is_active": c.is_active,
            "is_suspended": c.is_suspended,
            "state": c.customer_profile.state,
            "district": c.customer_profile.district,
            "address": c.customer_profile.address,
            "created_at": c.created_at,
        }
        for c in customers
    ]


@router.patch("/users/{user_id}/status", response_model=MessageResponse)
def update_user_suspension(
    user_id: int,
    payload: AccountStatusUpdate,
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if user.role == "admin" or user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrator accounts cannot be suspended here.",
        )

    user.is_suspended = payload.is_suspended
    if payload.is_suspended:
        user.token_version += 1
        create_notification(
            db,
            user_id=user.id,
            notif_type="account_suspended",
            title="Account Suspended",
            message=payload.reason or "Your account has been suspended by an administrator.",
        )
    else:
        create_notification(
            db,
            user_id=user.id,
            notif_type="account_reactivated",
            title="Account Reactivated",
            message="Your account access has been restored by an administrator.",
        )

    db.commit()
    action = "suspended" if payload.is_suspended else "reactivated"
    return MessageResponse(message=f"User account {action} successfully.")


@router.get("/products", response_model=List[ProductOut])
def admin_list_products(
    search: Optional[str] = Query(None),
    include_inactive: bool = Query(True),
    db: Session = Depends(get_db),
):
    stmt = select(Product).options(
        joinedload(Product.category),
        joinedload(Product.farmer).joinedload(User.farmer_profile),
    )
    if not include_inactive:
        stmt = stmt.where(Product.is_active.is_(True))
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(or_(Product.name.ilike(term), Product.product_location.ilike(term)))
    products = db.scalars(stmt.order_by(Product.created_at.desc())).unique().all()
    return [serialize_product(p) for p in products]


@router.patch("/products/{product_id}/toggle", response_model=MessageResponse)
def admin_toggle_product(
    product_id: int,
    is_active: bool = Query(...),
    db: Session = Depends(get_db),
):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    product.is_active = is_active
    if not is_active:
        product.availability_status = "sold_out"
        create_notification(
            db,
            user_id=product.farmer_id,
            notif_type="product_moderated",
            title="Product Listing Removed",
            message=f"Your product listing '{product.name}' was deactivated by an administrator.",
            link_url="/farmer/products",
        )
    db.commit()
    return MessageResponse(message="Product status updated.")


@router.get("/orders", response_model=List[OrderOut])
def admin_list_orders(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
):
    stmt = select(Order).options(
        joinedload(Order.customer),
        joinedload(Order.farmer).joinedload(User.farmer_profile),
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.status_history).joinedload(OrderStatusHistory.changer),
    )
    if status_filter:
        stmt = stmt.where(Order.status == status_filter)
    orders = db.scalars(stmt.order_by(Order.created_at.desc())).unique().all()
    return [serialize_order(o) for o in orders]


@router.get("/community/posts", response_model=List[CommunityPostOut])
def admin_list_posts(
    include_inactive: bool = Query(True),
    db: Session = Depends(get_db),
):
    stmt = select(CommunityPost).options(
        joinedload(CommunityPost.category),
        joinedload(CommunityPost.author).joinedload(User.farmer_profile),
    )
    if not include_inactive:
        stmt = stmt.where(CommunityPost.is_active.is_(True))
    posts = db.scalars(stmt.order_by(CommunityPost.created_at.desc())).unique().all()
    return [serialize_post(p) for p in posts]


@router.patch("/community/posts/{post_id}/toggle", response_model=MessageResponse)
def admin_toggle_post(
    post_id: int,
    is_active: bool = Query(...),
    db: Session = Depends(get_db),
):
    post = db.get(CommunityPost, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Community post not found.")
    post.is_active = is_active
    db.commit()
    return MessageResponse(message="Community post moderation status updated.")


@router.get("/reviews", response_model=List[ReviewOut])
def admin_list_reviews(db: Session = Depends(get_db)):
    reviews = (
        db.scalars(
            select(Review)
            .options(
                joinedload(Review.customer),
                joinedload(Review.farmer),
                joinedload(Review.product),
            )
            .order_by(Review.created_at.desc())
        )
        .unique()
        .all()
    )
    return [serialize_review(r) for r in reviews]


@router.patch("/reviews/{review_id}/toggle", response_model=MessageResponse)
def admin_toggle_review(
    review_id: int,
    is_active: bool = Query(...),
    db: Session = Depends(get_db),
):
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found.")
    review.is_active = is_active
    db.flush()
    recalculate_farmer_rating(db, review.farmer_id)
    db.commit()
    return MessageResponse(message="Review moderation status updated.")


@router.get("/reports", response_model=List[ReportOut])
def admin_list_reports(
    status_filter: Optional[str] = Query(None, alias="status"),
    target_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(Report).options(joinedload(Report.reporter))
    if status_filter:
        stmt = stmt.where(Report.status == status_filter)
    if target_type:
        stmt = stmt.where(Report.target_type == target_type)
    reports = db.scalars(stmt.order_by(Report.created_at.desc())).unique().all()
    return [
        ReportOut(
            id=r.id,
            reporter_id=r.reporter_id,
            reporter_name=r.reporter.full_name if r.reporter else "",
            target_type=r.target_type,
            target_id=r.target_id,
            reason=r.reason,
            details=r.details,
            status=r.status,
            resolved_by=r.resolved_by,
            resolution_notes=r.resolution_notes,
            created_at=r.created_at,
        )
        for r in reports
    ]


@router.patch("/reports/{report_id}", response_model=ReportOut)
def resolve_report(
    report_id: int,
    payload: ReportResolveRequest,
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    report = db.scalar(
        select(Report).options(joinedload(Report.reporter)).where(Report.id == report_id)
    )
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    if payload.deactivate_target:
        if report.target_type == "community_post":
            post = db.get(CommunityPost, report.target_id)
            if post:
                post.is_active = False
        elif report.target_type == "post_comment":
            comment = db.get(PostComment, report.target_id)
            if comment and comment.is_active:
                comment.is_active = False
                post = db.get(CommunityPost, comment.post_id)
                if post:
                    post.comments_count = max(0, post.comments_count - 1)
        elif report.target_type == "product":
            prod = db.get(Product, report.target_id)
            if prod:
                prod.is_active = False
                prod.availability_status = "sold_out"
        elif report.target_type == "review":
            rev = db.get(Review, report.target_id)
            if rev:
                rev.is_active = False
                db.flush()
                recalculate_farmer_rating(db, rev.farmer_id)

    report.status = payload.status
    report.resolved_by = current_admin.id
    report.resolution_notes = payload.resolution_notes
    db.commit()
    db.refresh(report)

    return ReportOut(
        id=report.id,
        reporter_id=report.reporter_id,
        reporter_name=report.reporter.full_name if report.reporter else "",
        target_type=report.target_type,
        target_id=report.target_id,
        reason=report.reason,
        details=report.details,
        status=report.status,
        resolved_by=report.resolved_by,
        resolution_notes=report.resolution_notes,
        created_at=report.created_at,
    )
