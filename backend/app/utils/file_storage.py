from io import BytesIO
from pathlib import Path
from typing import Tuple
import uuid

from fastapi import HTTPException, UploadFile, status
from PIL import Image, UnidentifiedImageError

from app.config import get_settings


ALLOWED_IMAGE_FORMATS = {
    "JPEG": ("jpg", "image/jpeg"),
    "PNG": ("png", "image/png"),
    "WEBP": ("webp", "image/webp"),
}


def _ensure_dirs() -> None:
    settings = get_settings()
    settings.public_upload_path.mkdir(parents=True, exist_ok=True)
    settings.private_doc_path.mkdir(parents=True, exist_ok=True)


def _validate_image_bytes(data: bytes, max_mb: int) -> Tuple[str, str]:
    max_bytes = max_mb * 1024 * 1024
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded image file is empty.")
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image exceeds maximum allowed size of {max_mb} MB.",
        )
    try:
        img = Image.open(BytesIO(data))
        fmt = img.format
        img.verify()
    except (UnidentifiedImageError, Exception):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image file. Only JPEG, PNG, and WEBP images are allowed.",
        )
    if fmt not in ALLOWED_IMAGE_FORMATS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Only JPEG, PNG, and WEBP are allowed.",
        )
    return ALLOWED_IMAGE_FORMATS[fmt]


def _validate_document_bytes(data: bytes, max_mb: int) -> Tuple[str, str]:
    max_bytes = max_mb * 1024 * 1024
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded document is empty.")
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Document exceeds maximum allowed size of {max_mb} MB.",
        )
    if data.startswith(b"%PDF-"):
        return ("pdf", "application/pdf")
    return _validate_image_bytes(data, max_mb)


def _configure_cloudinary() -> None:
    import cloudinary

    settings = get_settings()
    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
        secure=True,
    )


def _get_supabase_client():
    from supabase import create_client

    settings = get_settings()
    return create_client(settings.SUPABASE_URL.strip(), settings.SUPABASE_SERVICE_ROLE_KEY.strip())


async def save_public_image(file: UploadFile, folder: str) -> str:
    settings = get_settings()
    data = await file.read()
    ext, mime_type = _validate_image_bytes(data, settings.MAX_IMAGE_SIZE_MB)

    safe_folder = "".join(ch for ch in folder if ch.isalnum() or ch in ("-", "_")) or "general"

    if settings.is_supabase_storage_configured:
        sb = _get_supabase_client()
        storage_path = f"{safe_folder}/{uuid.uuid4().hex}.{ext}"
        sb.storage.from_(settings.SUPABASE_PUBLIC_BUCKET).upload(
            storage_path,
            data,
            file_options={"content-type": mime_type},
        )
        return sb.storage.from_(settings.SUPABASE_PUBLIC_BUCKET).get_public_url(storage_path)

    if settings.is_cloudinary_configured:
        import cloudinary.uploader

        _configure_cloudinary()
        result = cloudinary.uploader.upload(
            data,
            folder=f"smart_farmer_connect/{safe_folder}",
            resource_type="image",
        )
        return result["secure_url"]

    _ensure_dirs()
    target_dir = settings.public_upload_path / safe_folder
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.{ext}"
    (target_dir / filename).write_bytes(data)
    return f"/uploads/{safe_folder}/{filename}"


async def save_private_verification_doc(file: UploadFile) -> Tuple[str, str]:
    """
    Store identity verification document securely outside public serving routes.
    Returns (opaque_storage_reference, verified_mime_type).
    """
    settings = get_settings()
    data = await file.read()
    ext, mime_type = _validate_document_bytes(data, settings.MAX_DOC_SIZE_MB)

    if settings.is_supabase_storage_configured:
        sb = _get_supabase_client()
        storage_path = f"{uuid.uuid4().hex}.{ext}"
        sb.storage.from_(settings.SUPABASE_PRIVATE_BUCKET).upload(
            storage_path,
            data,
            file_options={"content-type": mime_type},
        )
        return (f"supabase_private://{settings.SUPABASE_PRIVATE_BUCKET}/{storage_path}", mime_type)

    if settings.is_cloudinary_configured:
        import cloudinary.uploader

        _configure_cloudinary()
        resource_type = "raw" if ext == "pdf" else "image"
        result = cloudinary.uploader.upload(
            data,
            folder="smart_farmer_connect/private_verifications",
            resource_type=resource_type,
            type="authenticated",
        )
        return (f"cloudinary_auth://{resource_type}/{result['public_id']}.{ext}", mime_type)

    _ensure_dirs()
    filename = f"{uuid.uuid4().hex}.{ext}"
    (settings.private_doc_path / filename).write_bytes(data)
    return (f"private://{filename}", mime_type)


def resolve_private_doc_path(storage_ref: str) -> Path:
    settings = get_settings()
    if not storage_ref.startswith("private://"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Local document file not found.")
    filename = storage_ref.replace("private://", "", 1)
    safe_name = Path(filename).name
    full_path = (settings.private_doc_path / safe_name).resolve()
    if not str(full_path).startswith(str(settings.private_doc_path.resolve())) or not full_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verification document not found.")
    return full_path


def get_private_cloudinary_signed_url(storage_ref: str) -> str:
    import cloudinary.utils

    _configure_cloudinary()
    without_scheme = storage_ref.replace("cloudinary_auth://", "", 1)
    resource_type, public_id_with_ext = without_scheme.split("/", 1)
    public_id = public_id_with_ext.rsplit(".", 1)[0]
    url, _ = cloudinary.utils.cloudinary_url(
        public_id,
        resource_type=resource_type,
        type="authenticated",
        sign_url=True,
        secure=True,
    )
    return url


def get_private_supabase_signed_url(storage_ref: str, expires_in: int = 120) -> str:
    sb = _get_supabase_client()
    without_scheme = storage_ref.replace("supabase_private://", "", 1)
    bucket, path = without_scheme.split("/", 1)
    res = sb.storage.from_(bucket).create_signed_url(path, expires_in)
    signed_url = res.get("signedURL") or res.get("signedUrl") or res.get("signed_url")
    if not signed_url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unable to generate signed document URL.")
    return signed_url
