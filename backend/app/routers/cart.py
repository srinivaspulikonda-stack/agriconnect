from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import require_role
from app.models import Cart, CartItem, Product, User
from app.schemas.common import MessageResponse
from app.schemas.order import CartItemAdd, CartItemOut, CartItemUpdate, CartOut


router = APIRouter(prefix="/cart", tags=["Shopping Cart"])


def _get_or_create_cart(db: Session, customer_id: int) -> Cart:
    cart = db.scalar(
        select(Cart)
        .options(
            joinedload(Cart.items)
            .joinedload(CartItem.product)
            .joinedload(Product.farmer)
            .joinedload(User.farmer_profile)
        )
        .where(Cart.customer_id == customer_id)
    )
    if not cart:
        cart = Cart(customer_id=customer_id)
        db.add(cart)
        db.commit()
        cart = db.scalar(
            select(Cart)
            .options(
                joinedload(Cart.items)
                .joinedload(CartItem.product)
                .joinedload(Product.farmer)
                .joinedload(User.farmer_profile)
            )
            .where(Cart.id == cart.id)
        )
    return cart


def _serialize_cart(cart: Cart) -> CartOut:
    items_out = []
    subtotal = 0.0
    for ci in sorted(cart.items, key=lambda x: x.created_at):
        p = ci.product
        farmer = p.farmer
        fp = farmer.farmer_profile if farmer else None
        is_verified = bool(fp.is_verified) if fp else False
        avail_qty = float(p.available_quantity)
        qty = float(ci.quantity)
        price = float(p.price)
        line_total = round(price * qty, 2)
        in_stock = (
            p.is_active
            and p.availability_status == "available"
            and avail_qty >= qty
            and farmer.is_active
            and not farmer.is_suspended
            and is_verified
        )
        subtotal += line_total
        items_out.append(
            CartItemOut(
                id=ci.id,
                product_id=p.id,
                product_name=p.name,
                image_url=p.image_url,
                price=price,
                price_unit=p.price_unit,
                quantity=qty,
                quantity_unit=p.quantity_unit,
                available_quantity=avail_qty,
                availability_status=p.availability_status,
                line_total=line_total,
                farmer_id=farmer.id,
                farmer_name=farmer.full_name,
                farmer_location=f"{fp.village}, {fp.district}" if fp else p.product_location,
                is_verified_farmer=is_verified,
                is_in_stock=in_stock,
            )
        )
    subtotal = round(subtotal, 2)
    return CartOut(
        id=cart.id,
        items=items_out,
        total_items=len(items_out),
        subtotal_amount=subtotal,
        final_amount=subtotal,
    )


@router.get("", response_model=CartOut)
def get_my_cart(
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    cart = _get_or_create_cart(db, current_user.id)
    return _serialize_cart(cart)


@router.post("/items", response_model=CartOut, status_code=status.HTTP_201_CREATED)
def add_to_cart(
    payload: CartItemAdd,
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product)
        .options(joinedload(Product.farmer).joinedload(User.farmer_profile))
        .where(Product.id == payload.product_id, Product.is_active.is_(True))
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")

    fp = product.farmer.farmer_profile if product.farmer else None
    if not product.farmer.is_active or product.farmer.is_suspended or not fp or not fp.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This product is currently unavailable for purchase.",
        )
    if product.availability_status != "available" or float(product.available_quantity) <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This product is currently sold out.",
        )

    cart = _get_or_create_cart(db, current_user.id)
    existing_item = next((i for i in cart.items if i.product_id == product.id), None)
    new_qty = (float(existing_item.quantity) if existing_item else 0.0) + payload.quantity

    if new_qty > float(product.available_quantity):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Requested quantity exceeds available stock ({float(product.available_quantity)} {product.quantity_unit}).",
        )

    if existing_item:
        existing_item.quantity = new_qty
    else:
        db.add(CartItem(cart_id=cart.id, product_id=product.id, quantity=payload.quantity))

    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(db, current_user.id)
    return _serialize_cart(cart)


@router.put("/items/{item_id}", response_model=CartOut)
def update_cart_item(
    item_id: int,
    payload: CartItemUpdate,
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    cart = _get_or_create_cart(db, current_user.id)
    item = next((i for i in cart.items if i.id == item_id), None)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")

    product = item.product
    if not product.is_active or product.availability_status != "available":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is no longer available.")
    if payload.quantity > float(product.available_quantity):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Only {float(product.available_quantity)} {product.quantity_unit} available in stock.",
        )

    item.quantity = payload.quantity
    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(db, current_user.id)
    return _serialize_cart(cart)


@router.delete("/items/{item_id}", response_model=CartOut)
def remove_cart_item(
    item_id: int,
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    cart = _get_or_create_cart(db, current_user.id)
    item = next((i for i in cart.items if i.id == item_id), None)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")

    db.delete(item)
    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(db, current_user.id)
    return _serialize_cart(cart)


@router.delete("", response_model=MessageResponse)
def clear_cart(
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    cart = _get_or_create_cart(db, current_user.id)
    for item in list(cart.items):
        db.delete(item)
    db.commit()
    return MessageResponse(message="Shopping cart cleared.")
