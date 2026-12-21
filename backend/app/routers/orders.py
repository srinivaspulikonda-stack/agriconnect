from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import get_current_user, require_role
from app.models import (
    Cart,
    CartItem,
    Order,
    OrderItem,
    OrderStatusHistory,
    Product,
    User,
)
from app.schemas.order import CheckoutRequest, OrderOut, OrderStatusUpdateRequest
from app.services.notifications import create_notification
from app.services.serializers import serialize_order


router = APIRouter(prefix="/orders", tags=["Orders"])


FARMER_ALLOWED_TRANSITIONS = {
    "pending": {"accepted", "rejected"},
    "accepted": {"processing", "shipped", "cancelled"},
    "processing": {"shipped", "delivered", "cancelled"},
    "shipped": {"delivered"},
}


def _order_query():
    return select(Order).options(
        joinedload(Order.customer),
        joinedload(Order.farmer).joinedload(User.farmer_profile),
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.status_history).joinedload(OrderStatusHistory.changer),
    )


def _restore_order_stock(db: Session, order: Order) -> None:
    for item in order.items:
        product = db.scalar(select(Product).where(Product.id == item.product_id).with_for_update())
        if product:
            new_qty = Decimal(str(product.available_quantity)) + Decimal(str(item.quantity))
            product.available_quantity = new_qty
            if new_qty > 0 and product.is_active:
                product.availability_status = "available"


@router.post("/checkout", response_model=List[OrderOut], status_code=status.HTTP_201_CREATED)
def checkout_cart(
    payload: CheckoutRequest,
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    if payload.idempotency_key:
        existing_orders = db.scalars(
            _order_query().where(
                Order.customer_id == current_user.id,
                Order.idempotency_key == payload.idempotency_key,
            )
        ).unique().all()
        if existing_orders:
            return [serialize_order(o) for o in existing_orders]

    cart = db.scalar(
        select(Cart).options(joinedload(Cart.items)).where(Cart.customer_id == current_user.id)
    )
    if not cart or not cart.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your shopping cart is empty.",
        )

    product_ids = sorted({ci.product_id for ci in cart.items})
    locked_products = {
        p.id: p
        for p in db.scalars(
            select(Product)
            .where(Product.id.in_(product_ids))
            .with_for_update()
        ).all()
    }
    farmer_ids = sorted({p.farmer_id for p in locked_products.values()})
    farmers_map = (
        {
            u.id: u
            for u in db.scalars(
                select(User)
                .options(joinedload(User.farmer_profile))
                .where(User.id.in_(farmer_ids))
            )
            .unique()
            .all()
        }
        if farmer_ids
        else {}
    )

    items_by_farmer = defaultdict(list)
    for ci in cart.items:
        product = locked_products.get(ci.product_id)
        if not product or not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="One or more products in your cart are no longer available.",
            )
        farmer = farmers_map.get(product.farmer_id)
        fp = farmer.farmer_profile if farmer else None
        if not farmer or not farmer.is_active or farmer.is_suspended or not fp or not fp.is_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Farmer for '{product.name}' is not currently eligible for orders.",
            )
        if product.availability_status != "available":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"'{product.name}' is currently marked as sold out.",
            )
        if Decimal(str(product.available_quantity)) < Decimal(str(ci.quantity)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for '{product.name}'. Available: {float(product.available_quantity)} {product.quantity_unit}.",
            )
        items_by_farmer[product.farmer_id].append((ci, product))

    created_order_ids: List[int] = []
    date_tag = datetime.now(timezone.utc).strftime("%Y%m%d")

    for farmer_id, pairs in items_by_farmer.items():
        subtotal = Decimal("0.00")
        order_items_to_create = []
        for ci, product in pairs:
            unit_price = Decimal(str(product.price))
            qty = Decimal(str(ci.quantity))
            line_total = (unit_price * qty).quantize(Decimal("0.01"))
            subtotal += line_total

            remaining = Decimal(str(product.available_quantity)) - qty
            product.available_quantity = remaining
            if remaining <= 0:
                product.available_quantity = Decimal("0")
                product.availability_status = "sold_out"

            order_items_to_create.append(
                OrderItem(
                    product_id=product.id,
                    product_name_snapshot=product.name,
                    unit_price_snapshot=unit_price,
                    price_unit_snapshot=product.price_unit,
                    quantity=qty,
                    quantity_unit_snapshot=product.quantity_unit,
                    line_total=line_total,
                )
            )

        order_num = f"SFC-{date_tag}-{uuid.uuid4().hex[:6].upper()}"
        payment_status = "offline_arranged" if payload.payment_method == "offline" else "pending"
        order = Order(
            order_number=order_num,
            customer_id=current_user.id,
            farmer_id=farmer_id,
            delivery_name=payload.delivery_name.strip(),
            delivery_mobile=payload.delivery_mobile.strip(),
            delivery_state=payload.delivery_state.strip(),
            delivery_district=payload.delivery_district.strip(),
            delivery_address=payload.delivery_address.strip(),
            delivery_notes=payload.delivery_notes.strip() if payload.delivery_notes else None,
            payment_method=payload.payment_method,
            payment_status=payment_status,
            subtotal_amount=subtotal,
            total_amount=subtotal,
            status="pending",
            idempotency_key=payload.idempotency_key,
        )
        order.items = order_items_to_create
        order.status_history = [
            OrderStatusHistory(
                status="pending",
                changed_by=current_user.id,
                notes=f"Order placed via {payload.payment_method.upper()}.",
            )
        ]
        db.add(order)
        db.flush()
        created_order_ids.append(order.id)

        create_notification(
            db,
            user_id=farmer_id,
            notif_type="new_order",
            title="New Order Received",
            message=f"{current_user.full_name} placed order {order_num} totaling ₹{float(subtotal):.2f}.",
            link_url="/farmer/orders",
        )

    for ci in list(cart.items):
        db.delete(ci)

    db.commit()

    orders = db.scalars(_order_query().where(Order.id.in_(created_order_ids))).unique().all()
    return [serialize_order(o) for o in orders]


@router.get("/customer", response_model=List[OrderOut])
def list_customer_orders(
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    stmt = _order_query().where(Order.customer_id == current_user.id)
    if status_filter:
        stmt = stmt.where(Order.status == status_filter)
    orders = db.scalars(stmt.order_by(Order.created_at.desc())).unique().all()
    return [serialize_order(o) for o in orders]


@router.get("/farmer", response_model=List[OrderOut])
def list_farmer_orders(
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    stmt = _order_query().where(Order.farmer_id == current_user.id)
    if status_filter:
        stmt = stmt.where(Order.status == status_filter)
    orders = db.scalars(stmt.order_by(Order.created_at.desc())).unique().all()
    return [serialize_order(o) for o in orders]


@router.get("/{order_id}", response_model=OrderOut)
def get_order_detail(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.scalar(_order_query().where(Order.id == order_id))
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    if current_user.role != "admin" and current_user.id not in (order.customer_id, order.farmer_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view this order.",
        )
    return serialize_order(order)


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.scalar(_order_query().where(Order.id == order_id))
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")

    new_status = payload.status

    if current_user.role == "customer":
        if order.customer_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your order.")
        if new_status != "cancelled":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Customers can only cancel eligible orders.",
            )
        if order.status not in ("pending", "accepted"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Order cannot be cancelled once it is {order.status}.",
            )
        _restore_order_stock(db, order)
        order.status = "cancelled"
        order.cancellation_reason = payload.reason or payload.notes or "Cancelled by customer."
        order.status_history.append(
            OrderStatusHistory(
                status="cancelled",
                changed_by=current_user.id,
                notes=order.cancellation_reason,
            )
        )
        create_notification(
            db,
            user_id=order.farmer_id,
            notif_type="order_cancelled",
            title=f"Order {order.order_number} Cancelled",
            message=f"{current_user.full_name} cancelled order {order.order_number}.",
            link_url="/farmer/orders",
        )
    elif current_user.role == "farmer":
        if order.farmer_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your order.")
        allowed = FARMER_ALLOWED_TRANSITIONS.get(order.status, set())
        if new_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid transition from '{order.status}' to '{new_status}'.",
            )
        if new_status in ("rejected", "cancelled"):
            _restore_order_stock(db, order)
            if new_status == "rejected":
                order.rejection_reason = payload.reason or payload.notes or "Rejected by farmer."
            else:
                order.cancellation_reason = payload.reason or payload.notes or "Cancelled by farmer."
        if new_status == "delivered" and order.payment_method == "cod":
            order.payment_status = "paid"

        order.status = new_status
        order.status_history.append(
            OrderStatusHistory(
                status=new_status,
                changed_by=current_user.id,
                notes=payload.notes or payload.reason,
            )
        )
        create_notification(
            db,
            user_id=order.customer_id,
            notif_type=f"order_{new_status}",
            title=f"Order {order.order_number} {new_status.title()}",
            message=f"Your order {order.order_number} from {current_user.full_name} is now {new_status}.",
            link_url="/customer/orders",
        )
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to change order status.")

    db.commit()
    db.expire_all()
    refreshed = db.scalar(_order_query().where(Order.id == order.id))
    return serialize_order(refreshed)
