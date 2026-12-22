from datetime import datetime, timezone
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import get_current_user, require_role
from app.models import FarmerProfile, FarmerVerification, User
from app.schemas.profile import VerificationOut
from app.services.notifications import create_notification
from app.services.serializers import serialize_verification
from app.utils.file_storage import (
    get_private_cloudinary_signed_url,
    get_private_supabase_signed_url,
    resolve_private_doc_path,
    save_private_verification_doc,
    save_public_image,
)


router = APIRouter(prefix="/verification", tags=["Farmer Verification"])


@router.get("/me", response_model=VerificationOut)
def get_my_verification(
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    fp = db.scalar(
        select(FarmerProfile)
        .options(joinedload(FarmerProfile.user), joinedload(FarmerProfile.verification))
        .where(FarmerProfile.user_id == current_user.id)
    )
    if not fp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer profile not found.")
    return serialize_verification(fp, fp.verification)


@router.post("/submit", response_model=VerificationOut, status_code=status.HTTP_201_CREATED)
async def submit_verification(
    farmer_name: str = Form(..., min_length=2, max_length=120),
    mobile_number: str = Form(..., min_length=8, max_length=20),
    farm_location: str = Form(..., min_length=3, max_length=255),
    village: str = Form(..., min_length=2, max_length=120),
    district: str = Form(..., min_length=2, max_length=100),
    farming_experience: str = Form(..., min_length=1, max_length=100),
    type_of_farming: str = Form(..., min_length=2, max_length=120),
    identity_document: Optional[UploadFile] = File(None),
    aadhaar_document: Optional[UploadFile] = File(None),
    land_1b_document: Optional[UploadFile] = File(None),
    farm_photos: List[UploadFile] = File(default=[]),
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    fp = db.scalar(
        select(FarmerProfile)
        .options(joinedload(FarmerProfile.user), joinedload(FarmerProfile.verification))
        .where(FarmerProfile.user_id == current_user.id)
    )
    if not fp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer profile not found.")

    if fp.verification_status == "approved" and fp.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your farmer account is already verified.",
        )

    existing = fp.verification
    aadhaar_file = aadhaar_document if (aadhaar_document and aadhaar_document.filename) else identity_document
    if aadhaar_file and aadhaar_file.filename:
        doc_ref, doc_mime = await save_private_verification_doc(aadhaar_file)
    elif existing and existing.identity_document_ref:
        doc_ref = existing.identity_document_ref
        doc_mime = existing.identity_document_mime
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Aadhaar identity verification document is required.",
        )

    if land_1b_document and land_1b_document.filename:
        land_ref, land_mime = await save_private_verification_doc(land_1b_document)
    elif existing and existing.land_1b_document_ref:
        land_ref = existing.land_1b_document_ref
        land_mime = existing.land_1b_document_mime
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="1B land record document is required.",
        )

    uploaded_photos: List[str] = []
    valid_photos = [p for p in farm_photos if p and p.filename]
    if len(valid_photos) > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You can upload at most 5 farm photographs.",
        )
    for photo in valid_photos:
        uploaded_photos.append(await save_public_image(photo, "farm_photos"))

    now = datetime.now(timezone.utc)
    if existing:
        existing.farmer_name = farmer_name.strip()
        existing.mobile_number = mobile_number.strip()
        existing.farm_location = farm_location.strip()
        existing.village = village.strip()
        existing.district = district.strip()
        existing.farming_experience = farming_experience.strip()
        existing.type_of_farming = type_of_farming.strip()
        existing.identity_document_ref = doc_ref
        existing.identity_document_mime = doc_mime
        existing.land_1b_document_ref = land_ref
        existing.land_1b_document_mime = land_mime
        if uploaded_photos:
            existing.farm_photo_urls = uploaded_photos
        existing.status = "pending"
        existing.rejection_reason = None
        existing.reviewed_by = None
        existing.reviewed_at = None
        existing.submitted_at = now
        verification = existing
    else:
        verification = FarmerVerification(
            farmer_profile_id=fp.id,
            farmer_name=farmer_name.strip(),
            mobile_number=mobile_number.strip(),
            farm_location=farm_location.strip(),
            village=village.strip(),
            district=district.strip(),
            farming_experience=farming_experience.strip(),
            type_of_farming=type_of_farming.strip(),
            identity_document_ref=doc_ref,
            identity_document_mime=doc_mime,
            land_1b_document_ref=land_ref,
            land_1b_document_mime=land_mime,
            farm_photo_urls=uploaded_photos,
            status="pending",
            submitted_at=now,
        )
        db.add(verification)

    # Always force unverified & pending; farmers cannot self-approve
    fp.verification_status = "pending"
    fp.is_verified = False

    # Notify admins of pending verification request
    admins = db.scalars(select(User).where(User.role == "admin", User.is_active.is_(True))).all()
    for admin in admins:
        create_notification(
            db,
            user_id=admin.id,
            notif_type="verification_submitted",
            title="New Farmer Verification Request",
            message=f"{current_user.full_name} ({district.strip()}) submitted verification documents for review.",
            link_url="/admin/verifications",
        )

    db.commit()
    db.refresh(fp)
    db.refresh(verification)
    return serialize_verification(fp, verification)


@router.get("/{verification_id}/document")
def download_verification_document(
    verification_id: int,
    doc_type: Literal["aadhaar", "land_1b"] = Query("aadhaar"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    verification = db.scalar(
        select(FarmerVerification)
        .options(joinedload(FarmerVerification.farmer_profile))
        .where(FarmerVerification.id == verification_id)
    )
    if not verification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verification record not found.")

    is_owner = verification.farmer_profile.user_id == current_user.id
    is_admin = current_user.role == "admin"
    if not (is_owner or is_admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access this verification document.",
        )

    if doc_type == "land_1b":
        ref = verification.land_1b_document_ref
        mime = verification.land_1b_document_mime or "application/pdf"
    else:
        ref = verification.identity_document_ref
        mime = verification.identity_document_mime

    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requested document has not been uploaded.")

    if ref.startswith("supabase_private://"):
        signed_url = get_private_supabase_signed_url(ref)
        return RedirectResponse(url=signed_url)

    if ref.startswith("cloudinary_auth://"):
        signed_url = get_private_cloudinary_signed_url(ref)
        return RedirectResponse(url=signed_url)

    path = resolve_private_doc_path(ref)
    return FileResponse(path=str(path), media_type=mime)
