from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.config import get_settings
from app.database import SessionLocal
from app.routers import (
    admin,
    auth,
    cart,
    community,
    customers,
    farmers,
    messages,
    notifications,
    orders,
    products,
    public,
    reviews,
    verification,
)


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.public_upload_path.mkdir(parents=True, exist_ok=True)
    settings.private_doc_path.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Secure Farmer-to-Customer Marketplace and Agricultural Knowledge-Sharing Platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public uploads only (products, avatars, community photos, farm photos)
# Private verification documents are NEVER exposed via static file serving.
settings.public_upload_path.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(settings.public_upload_path)), name="uploads")

api_prefix = settings.API_V1_PREFIX
app.include_router(public.router, prefix=api_prefix)
app.include_router(auth.router, prefix=api_prefix)
app.include_router(farmers.router, prefix=api_prefix)
app.include_router(customers.router, prefix=api_prefix)
app.include_router(verification.router, prefix=api_prefix)
app.include_router(products.router, prefix=api_prefix)
app.include_router(cart.router, prefix=api_prefix)
app.include_router(orders.router, prefix=api_prefix)
app.include_router(community.router, prefix=api_prefix)
app.include_router(messages.router, prefix=api_prefix)
app.include_router(reviews.router, prefix=api_prefix)
app.include_router(notifications.router, prefix=api_prefix)
app.include_router(admin.router, prefix=api_prefix)


@app.get(f"{api_prefix}/health", tags=["Health"])
def health_check():
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected", "app": settings.APP_NAME}
    finally:
        db.close()
