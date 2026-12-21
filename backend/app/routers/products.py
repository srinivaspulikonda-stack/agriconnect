from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import require_role, require_verified_farmer
from app.models import CartItem, FarmerProfile, Product, ProductCategory, User
from app.schemas.common import MessageResponse
from app.schemas.product import (
    ProductCategoryOut,
    ProductCreate,
    ProductListResponse,
    ProductOut,
    ProductUpdate,
)
from app.services.serializers import serialize_product
from app.utils.file_storage import save_public_image


router = APIRouter(prefix="/products", tags=["Products & Marketplace"])


@router.get("/categories", response_model=List[ProductCategoryOut])
def list_product_categories(db: Session = Depends(get_db)):
    return db.scalars(select(ProductCategory).order_by(ProductCategory.id.asc())).all()


@router.get("", response_model=ProductListResponse)
def list_marketplace_products(
    search: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    category_slug: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    village: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    verified_only: bool = Query(True),
    availability_status: Optional[Literal["available", "sold_out"]] = Query(None),
    farmer_id: Optional[int] = Query(None),
    sort_by: Literal["recent", "price_asc", "price_desc"] = Query("recent"),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Product)
        .join(User, Product.farmer_id == User.id)
        .join(FarmerProfile, FarmerProfile.user_id == User.id)
        .join(ProductCategory, Product.category_id == ProductCategory.id)
        .options(
            joinedload(Product.category),
            joinedload(Product.farmer).joinedload(User.farmer_profile),
        )
        .where(
            Product.is_active.is_(True),
            User.is_active.is_(True),
            User.is_suspended.is_(False),
        )
    )

    if verified_only:
        stmt = stmt.where(FarmerProfile.is_verified.is_(True))

    if availability_status:
        stmt = stmt.where(Product.availability_status == availability_status)

    if farmer_id is not None:
        stmt = stmt.where(Product.farmer_id == farmer_id)

    if category_id is not None:
        stmt = stmt.where(Product.category_id == category_id)
    if category_slug:
        stmt = stmt.where(ProductCategory.slug == category_slug.strip().lower())

    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(or_(Product.name.ilike(term), Product.description.ilike(term)))

    if state:
        stmt = stmt.where(Product.state.ilike(f"%{state.strip()}%"))
    if district:
        stmt = stmt.where(Product.district.ilike(f"%{district.strip()}%"))
    if village:
        stmt = stmt.where(Product.village.ilike(f"%{village.strip()}%"))
    if location:
        loc_term = f"%{location.strip()}%"
        stmt = stmt.where(
            or_(
                Product.state.ilike(loc_term),
                Product.district.ilike(loc_term),
                Product.village.ilike(loc_term),
                Product.product_location.ilike(loc_term),
            )
        )

    if min_price is not None:
        stmt = stmt.where(Product.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    if sort_by == "price_asc":
        stmt = stmt.order_by(Product.price.asc(), Product.created_at.desc())
    elif sort_by == "price_desc":
        stmt = stmt.order_by(Product.price.desc(), Product.created_at.desc())
    else:
        stmt = stmt.order_by(Product.created_at.desc())

    products = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).unique().all()
    return ProductListResponse(
        items=[serialize_product(p) for p in products],
        total=int(total),
        page=page,
        page_size=page_size,
    )


@router.get("/mine", response_model=List[ProductOut])
def list_my_products(
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    products = db.scalars(
        select(Product)
        .options(
            joinedload(Product.category),
            joinedload(Product.farmer).joinedload(User.farmer_profile),
        )
        .where(Product.farmer_id == current_user.id, Product.is_active.is_(True))
        .order_by(Product.created_at.desc())
    ).unique().all()
    return [serialize_product(p) for p in products]


@router.post("/upload-image")
async def upload_product_image(
    file: UploadFile = File(...),
    current_user: User = Depends(require_verified_farmer),
):
    url = await save_public_image(file, "products")
    return {"image_url": url}


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    current_user: User = Depends(require_verified_farmer),
    db: Session = Depends(get_db),
):
    category = db.get(ProductCategory, payload.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product category not found.")

    fp = current_user.farmer_profile
    state = (payload.state or fp.state).strip()
    district = (payload.district or fp.district).strip()
    village = (payload.village or fp.village).strip()
    location = (payload.product_location or f"{village}, {district}, {state}").strip()
    avail_status = "sold_out" if payload.available_quantity == 0 else payload.availability_status

    product = Product(
        farmer_id=current_user.id,
        category_id=payload.category_id,
        name=payload.name.strip(),
        description=payload.description.strip(),
        image_url=payload.image_url,
        price=payload.price,
        price_unit=payload.price_unit.strip(),
        available_quantity=payload.available_quantity,
        quantity_unit=payload.quantity_unit.strip(),
        harvest_date=payload.harvest_date,
        state=state,
        district=district,
        village=village,
        product_location=location,
        availability_status=avail_status,
        is_active=True,
    )
    db.add(product)
    db.commit()

    created = db.scalar(
        select(Product)
        .options(
            joinedload(Product.category),
            joinedload(Product.farmer).joinedload(User.farmer_profile),
        )
        .where(Product.id == product.id)
    )
    return serialize_product(created)


@router.get("/{product_id}", response_model=ProductOut)
def get_product_detail(product_id: int, db: Session = Depends(get_db)):
    product = db.scalar(
        select(Product)
        .join(User, Product.farmer_id == User.id)
        .options(
            joinedload(Product.category),
            joinedload(Product.farmer).joinedload(User.farmer_profile),
        )
        .where(Product.id == product_id, Product.is_active.is_(True), User.is_active.is_(True))
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    return serialize_product(product)


@router.put("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    current_user: User = Depends(require_verified_farmer),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product)
        .options(
            joinedload(Product.category),
            joinedload(Product.farmer).joinedload(User.farmer_profile),
        )
        .where(Product.id == product_id, Product.is_active.is_(True))
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    if product.farmer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own products.")

    if payload.category_id is not None:
        cat = db.get(ProductCategory, payload.category_id)
        if not cat:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product category not found.")
        product.category_id = payload.category_id
    if payload.name is not None:
        product.name = payload.name.strip()
    if payload.description is not None:
        product.description = payload.description.strip()
    if payload.image_url is not None:
        product.image_url = payload.image_url
    if payload.price is not None:
        product.price = payload.price
    if payload.price_unit is not None:
        product.price_unit = payload.price_unit.strip()
    if payload.available_quantity is not None:
        product.available_quantity = payload.available_quantity
        if payload.available_quantity == 0 and payload.availability_status is None:
            product.availability_status = "sold_out"
        elif payload.available_quantity > 0 and payload.availability_status is None and product.availability_status == "sold_out":
            product.availability_status = "available"
    if payload.quantity_unit is not None:
        product.quantity_unit = payload.quantity_unit.strip()
    if payload.harvest_date is not None:
        product.harvest_date = payload.harvest_date
    if payload.state is not None:
        product.state = payload.state.strip()
    if payload.district is not None:
        product.district = payload.district.strip()
    if payload.village is not None:
        product.village = payload.village.strip()
    if payload.product_location is not None:
        product.product_location = payload.product_location.strip()
    if payload.availability_status is not None:
        product.availability_status = payload.availability_status

    db.commit()
    db.refresh(product)
    updated = db.scalar(
        select(Product)
        .options(
            joinedload(Product.category),
            joinedload(Product.farmer).joinedload(User.farmer_profile),
        )
        .where(Product.id == product.id)
    )
    return serialize_product(updated)


@router.patch("/{product_id}/availability", response_model=ProductOut)
def set_product_availability(
    product_id: int,
    status_value: Literal["available", "sold_out"] = Query(..., alias="status"),
    current_user: User = Depends(require_verified_farmer),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product)
        .options(
            joinedload(Product.category),
            joinedload(Product.farmer).joinedload(User.farmer_profile),
        )
        .where(Product.id == product_id, Product.is_active.is_(True))
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    if product.farmer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own products.")
    if status_value == "available" and float(product.available_quantity) <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Increase available quantity above 0 before marking as available.",
        )

    product.availability_status = status_value
    db.commit()
    db.refresh(product)
    return serialize_product(product)


@router.delete("/{product_id}", response_model=MessageResponse)
def delete_product(
    product_id: int,
    current_user: User = Depends(require_verified_farmer),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product).where(Product.id == product_id, Product.is_active.is_(True))
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    if product.farmer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own products.")

    product.is_active = False
    product.availability_status = "sold_out"
    # Remove from active carts
    cart_items = db.scalars(select(CartItem).where(CartItem.product_id == product.id)).all()
    for ci in cart_items:
        db.delete(ci)
    db.commit()
    return MessageResponse(message="Product removed successfully.")
