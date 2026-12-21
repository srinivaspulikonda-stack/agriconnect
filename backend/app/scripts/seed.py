"""Seed initial lookup categories and default administrator account."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal
from app.models import PostCategory, ProductCategory, User
from app.security.auth_security import hash_password


PRODUCT_CATEGORIES = [
    ("Vegetables", "vegetables", "Fresh farm vegetables harvested directly from growers."),
    ("Fruits", "fruits", "Seasonal fresh fruits directly from orchards and farms."),
    ("Grains", "grains", "Rice, wheat, maize, and wholesome staple grains."),
    ("Pulses", "pulses", "Protein-rich lentils, chickpeas, green gram, and black gram."),
    ("Millets", "millets", "Nutritious traditional millets like ragi, jowar, and bajra."),
    ("Spices", "spices", "Aromatic farm-dried turmeric, chillies, pepper, and spices."),
    ("Flowers", "flowers", "Freshly harvested marigold, jasmine, roses, and floral crops."),
    ("Other Agricultural Products", "other-agricultural-products", "Honey, jaggery, seeds, oils, and allied farm produce."),
]

POST_CATEGORIES = [
    ("Crop Diseases", "crop-diseases", "Identify symptoms, blight, pests, and crop health issues.", False),
    ("Pesticide Information", "pesticide-information", "Discuss approved crop protection practices and label safety.", True),
    ("Organic Farming", "organic-farming", "Composting, bio-fertilizers, natural pest control, and zero-budget farming.", False),
    ("Fertilizers", "fertilizers", "Soil nutrition, NPK balance, micronutrients, and application schedules.", False),
    ("Irrigation", "irrigation", "Drip irrigation, sprinklers, water harvesting, and moisture conservation.", False),
    ("Modern Farming", "modern-farming", "Agri-tech, polyhouses, precision farming, and modern machinery.", False),
    ("Crop Cultivation", "crop-cultivation", "Sowing windows, seed selection, intercropping, and harvest practices.", False),
    ("General Discussions", "general-discussions", "Market trends, weather preparedness, and community knowledge exchange.", False),
]


def seed_categories(db: Session) -> None:
    for name, slug, desc in PRODUCT_CATEGORIES:
        existing = db.scalar(select(ProductCategory).where(ProductCategory.slug == slug))
        if not existing:
            db.add(ProductCategory(name=name, slug=slug, description=desc))

    for name, slug, desc, disclaimer in POST_CATEGORIES:
        existing = db.scalar(select(PostCategory).where(PostCategory.slug == slug))
        if not existing:
            db.add(
                PostCategory(
                    name=name,
                    slug=slug,
                    description=desc,
                    requires_pesticide_disclaimer=disclaimer,
                )
            )
    db.commit()


def seed_admin(db: Session) -> None:
    settings = get_settings()
    existing_admin = db.scalar(select(User).where(User.role == "admin"))
    if existing_admin:
        if existing_admin.email != settings.ADMIN_EMAIL.lower():
            existing_admin.email = settings.ADMIN_EMAIL.lower()
            existing_admin.password_hash = hash_password(settings.ADMIN_PASSWORD)
            db.commit()
        return
    admin = User(
        full_name=settings.ADMIN_FULL_NAME,
        email=settings.ADMIN_EMAIL.lower(),
        mobile_number=settings.ADMIN_MOBILE,
        password_hash=hash_password(settings.ADMIN_PASSWORD),
        role="admin",
        is_active=True,
        is_suspended=False,
        preferred_language="en",
    )
    db.add(admin)
    db.commit()


def seed_all() -> None:
    db = SessionLocal()
    try:
        seed_categories(db)
        seed_admin(db)
        print("Seeded product categories, post categories, and administrator account.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
