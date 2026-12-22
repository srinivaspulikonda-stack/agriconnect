from pathlib import Path
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    APP_NAME: str = "Smart Farmer Connect"
    ENVIRONMENT: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "postgresql+psycopg://postgres@127.0.0.1:5433/smart_farmer_connect"
    TEST_DATABASE_URL: str = "postgresql+psycopg://postgres@127.0.0.1:5433/smart_farmer_connect_test"

    JWT_SECRET_KEY: str = "dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    SUPABASE_URL: str = ""
    SUPABASE_SERVICE_ROLE_KEY: str = ""
    SUPABASE_PUBLIC_BUCKET: str = "agri-media"
    SUPABASE_PRIVATE_BUCKET: str = "private-verifications"

    LOCAL_PUBLIC_UPLOAD_DIR: str = "storage/public"
    LOCAL_PRIVATE_DOC_DIR: str = "storage/private_docs"
    MAX_IMAGE_SIZE_MB: int = 5
    MAX_DOC_SIZE_MB: int = 10

    ADMIN_FULL_NAME: str = "System Administrator"
    ADMIN_EMAIL: str = "admin@smartfarmerconnect.org"
    ADMIN_MOBILE: str = "9999999999"
    ADMIN_PASSWORD: str = "Admin@12345"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_cloudinary_configured(self) -> bool:
        return bool(
            self.CLOUDINARY_CLOUD_NAME.strip()
            and self.CLOUDINARY_API_KEY.strip()
            and self.CLOUDINARY_API_SECRET.strip()
        )

    @property
    def is_supabase_storage_configured(self) -> bool:
        return bool(
            self.SUPABASE_URL.strip()
            and self.SUPABASE_SERVICE_ROLE_KEY.strip()
        )

    @property
    def public_upload_path(self) -> Path:
        p = Path(self.LOCAL_PUBLIC_UPLOAD_DIR)
        return p if p.is_absolute() else (BACKEND_DIR / p)

    @property
    def private_doc_path(self) -> Path:
        p = Path(self.LOCAL_PRIVATE_DOC_DIR)
        return p if p.is_absolute() else (BACKEND_DIR / p)


@lru_cache()
def get_settings() -> Settings:
    return Settings()
