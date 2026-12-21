from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import FarmerProfile, Order, Product, User
from app.schemas.common import MessageResponse, PublicStatsResponse
from app.services.notifications import create_notification


router = APIRouter(prefix="/public", tags=["Public"])


class ContactMessageRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    subject: str = Field(..., min_length=3, max_length=200)
    message: str = Field(..., min_length=10, max_length=3000)


@router.get("/stats", response_model=PublicStatsResponse)
def get_public_platform_stats(db: Session = Depends(get_db)):
    registered_farmers = db.scalar(
        select(func.count(User.id)).where(User.role == "farmer", User.is_active.is_(True))
    ) or 0
    verified_farmers = db.scalar(
        select(func.count(FarmerProfile.id))
        .join(User, FarmerProfile.user_id == User.id)
        .where(FarmerProfile.is_verified.is_(True), User.is_active.is_(True))
    ) or 0
    available_products = db.scalar(
        select(func.count(Product.id))
        .join(User, Product.farmer_id == User.id)
        .join(FarmerProfile, FarmerProfile.user_id == User.id)
        .where(
            Product.is_active.is_(True),
            Product.availability_status == "available",
            Product.available_quantity > 0,
            FarmerProfile.is_verified.is_(True),
            User.is_active.is_(True),
            User.is_suspended.is_(False),
        )
    ) or 0
    registered_customers = db.scalar(
        select(func.count(User.id)).where(User.role == "customer", User.is_active.is_(True))
    ) or 0
    completed_orders = db.scalar(
        select(func.count(Order.id)).where(Order.status == "delivered")
    ) or 0

    return PublicStatsResponse(
        registered_farmers=int(registered_farmers),
        verified_farmers=int(verified_farmers),
        available_products=int(available_products),
        registered_customers=int(registered_customers),
        completed_orders=int(completed_orders),
    )


@router.post("/contact", response_model=MessageResponse)
def submit_contact_inquiry(payload: ContactMessageRequest, db: Session = Depends(get_db)):
    admins = db.scalars(select(User).where(User.role == "admin", User.is_active.is_(True))).all()
    for admin in admins:
        create_notification(
            db,
            user_id=admin.id,
            notif_type="contact_inquiry",
            title=f"Contact Inquiry: {payload.subject.strip()[:120]}",
            message=f"From {payload.full_name.strip()} ({payload.email}): {payload.message.strip()[:300]}",
            link_url="/admin/notifications",
        )
    db.commit()
    return MessageResponse(message="Thank you for reaching out. Our team has received your message.")
