from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import require_role
from app.models import CustomerProfile, User
from app.schemas.profile import CustomerProfileOut, CustomerProfileUpdate
from app.services.serializers import serialize_customer_profile
from app.utils.file_storage import save_public_image


router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/me/profile", response_model=CustomerProfileOut)
def get_my_customer_profile(
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    cp = db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == current_user.id))
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer profile not found.")
    return serialize_customer_profile(current_user, cp)


@router.put("/me/profile", response_model=CustomerProfileOut)
def update_my_customer_profile(
    payload: CustomerProfileUpdate,
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    cp = db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == current_user.id))
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer profile not found.")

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
        cp.state = payload.state.strip()
    if payload.district is not None:
        cp.district = payload.district.strip()
    if payload.address is not None:
        cp.address = payload.address.strip()

    db.commit()
    db.refresh(current_user)
    db.refresh(cp)
    return serialize_customer_profile(current_user, cp)


@router.post("/me/profile/photo", response_model=CustomerProfileOut)
async def upload_my_customer_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    cp = db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == current_user.id))
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer profile not found.")
    cp.profile_image_url = await save_public_image(file, "customer_profiles")
    db.commit()
    db.refresh(cp)
    return serialize_customer_profile(current_user, cp)
