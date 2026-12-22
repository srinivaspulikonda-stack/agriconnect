from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models import (
    Cart,
    CustomerProfile,
    FarmerProfile,
    FarmerVerification,
    PasswordResetToken,
    User,
)
from app.schemas.auth import (
    ChangePasswordRequest,
    CustomerRegisterRequest,
    FarmerRegisterRequest,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LanguagePreferenceUpdate,
    LoginRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserOut,
)
from app.schemas.common import MessageResponse
from app.security.auth_security import (
    create_access_token,
    generate_reset_token,
    hash_password,
    hash_reset_token,
    verify_password,
)
from app.services.notifications import create_notification
from app.services.serializers import serialize_user
from app.utils.file_storage import save_private_verification_doc
from app.utils.rate_limit import rate_limit_dependency


router = APIRouter(prefix="/auth", tags=["Authentication"])


def _ensure_unique_user(db: Session, email: str, mobile_number: str) -> None:
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )
    if db.scalar(select(User).where(User.mobile_number == mobile_number)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this mobile number already exists.",
        )


@router.post(
    "/register/farmer",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("register", 15, 60))],
)
async def register_farmer(
    full_name: str = Form(...),
    email: str = Form(...),
    mobile_number: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    state: str = Form(...),
    district: str = Form(...),
    village: str = Form(...),
    farm_address: str = Form(...),
    aadhaar_document: UploadFile = File(...),
    land_1b_document: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    try:
        payload = FarmerRegisterRequest(
            full_name=full_name,
            email=email,
            mobile_number=mobile_number,
            password=password,
            confirm_password=confirm_password,
            state=state,
            district=district,
            village=village,
            farm_address=farm_address,
        )
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=exc.errors(),
        )

    if not aadhaar_document.filename:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Aadhaar card document is mandatory for farmer registration.",
        )
    if not land_1b_document.filename:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="1B land record document is mandatory for farmer registration.",
        )

    _ensure_unique_user(db, payload.email, payload.mobile_number)

    aadhaar_ref, aadhaar_mime = await save_private_verification_doc(aadhaar_document)
    land_1b_ref, land_1b_mime = await save_private_verification_doc(land_1b_document)

    user = User(
        full_name=payload.full_name.strip(),
        email=payload.email,
        mobile_number=payload.mobile_number,
        password_hash=hash_password(payload.password),
        role="farmer",
        is_active=True,
        is_suspended=False,
        preferred_language="en",
    )
    db.add(user)
    db.flush()

    profile = FarmerProfile(
        user_id=user.id,
        state=payload.state.strip(),
        district=payload.district.strip(),
        village=payload.village.strip(),
        farm_address=payload.farm_address.strip(),
        verification_status="pending",
        is_verified=False,
    )
    db.add(profile)
    db.flush()

    verification = FarmerVerification(
        farmer_profile_id=profile.id,
        farmer_name=payload.full_name.strip(),
        mobile_number=payload.mobile_number,
        farm_location=payload.farm_address.strip(),
        village=payload.village.strip(),
        district=payload.district.strip(),
        farming_experience="Provided at registration",
        type_of_farming="Agricultural Produce",
        identity_document_ref=aadhaar_ref,
        identity_document_mime=aadhaar_mime,
        land_1b_document_ref=land_1b_ref,
        land_1b_document_mime=land_1b_mime,
        farm_photo_urls=[],
        status="pending",
        submitted_at=datetime.now(timezone.utc),
    )
    db.add(verification)

    admins = db.scalars(select(User).where(User.role == "admin", User.is_active.is_(True))).all()
    for admin in admins:
        create_notification(
            db,
            user_id=admin.id,
            notif_type="verification_submitted",
            title="New Farmer Verification Request",
            message=f"{user.full_name} ({profile.district}) registered with Aadhaar and 1B land documents for review.",
            link_url="/admin/verifications",
        )

    db.commit()

    user = db.scalar(
        select(User).options(joinedload(User.farmer_profile)).where(User.id == user.id)
    )
    token = create_access_token(str(user.id), user.role, user.token_version)
    return TokenResponse(access_token=token, user=serialize_user(user))


@router.post(
    "/register/customer",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("register", 15, 60))],
)
def register_customer(payload: CustomerRegisterRequest, db: Session = Depends(get_db)):
    _ensure_unique_user(db, payload.email, payload.mobile_number)

    user = User(
        full_name=payload.full_name.strip(),
        email=payload.email,
        mobile_number=payload.mobile_number,
        password_hash=hash_password(payload.password),
        role="customer",
        is_active=True,
        is_suspended=False,
        preferred_language="en",
    )
    db.add(user)
    db.flush()

    profile = CustomerProfile(
        user_id=user.id,
        state=payload.state.strip(),
        district=payload.district.strip(),
        address=payload.address.strip(),
    )
    cart = Cart(customer_id=user.id)
    db.add_all([profile, cart])
    db.commit()

    user = db.scalar(
        select(User).options(joinedload(User.customer_profile)).where(User.id == user.id)
    )
    token = create_access_token(str(user.id), user.role, user.token_version)
    return TokenResponse(access_token=token, user=serialize_user(user))


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_dependency("login", 20, 60))],
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(
        select(User)
        .options(joinedload(User.farmer_profile), joinedload(User.customer_profile))
        .where(User.email == payload.email)
    )
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is deactivated.",
        )
    if user.is_suspended:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been suspended. Please contact support.",
        )

    token = create_access_token(str(user.id), user.role, user.token_version)
    return TokenResponse(access_token=token, user=serialize_user(user))


@router.post("/logout", response_model=MessageResponse)
def logout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    current_user.token_version += 1
    db.commit()
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return serialize_user(current_user)


@router.patch("/me/language", response_model=UserOut)
def update_language_preference(
    payload: LanguagePreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    current_user.preferred_language = payload.preferred_language
    db.commit()
    db.refresh(current_user)
    return serialize_user(current_user)


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    dependencies=[Depends(rate_limit_dependency("forgot_password", 10, 60))],
)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    user = db.scalar(select(User).where(User.email == payload.email, User.is_active.is_(True)))
    dev_token = None

    if user:
        raw_token = generate_reset_token()
        token_hash = hash_reset_token(raw_token)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES)
        db.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=token_hash,
                expires_at=expires_at,
            )
        )
        db.commit()
        if settings.ENVIRONMENT.lower() in ("development", "test"):
            dev_token = raw_token

    return ForgotPasswordResponse(
        message="If an active account exists for that email, password reset instructions have been issued.",
        dev_reset_token=dev_token,
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit_dependency("reset_password", 10, 60))],
)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_hash = hash_reset_token(payload.token)
    now = datetime.now(timezone.utc)
    reset_entry = db.scalar(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.expires_at > now,
        )
    )
    if not reset_entry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )

    user = db.get(User, reset_entry.user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Associated user account is unavailable.",
        )

    user.password_hash = hash_password(payload.new_password)
    user.token_version += 1
    reset_entry.used_at = now
    db.commit()
    return MessageResponse(message="Password has been reset successfully. You may now log in.")


@router.post("/change-password", response_model=TokenResponse)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    current_user.password_hash = hash_password(payload.new_password)
    current_user.token_version += 1
    db.commit()
    db.refresh(current_user)
    new_token = create_access_token(
        str(current_user.id), current_user.role, current_user.token_version
    )
    return TokenResponse(access_token=new_token, user=serialize_user(current_user))
