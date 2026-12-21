from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class CartItemAdd(BaseModel):
    product_id: int
    quantity: float = Field(..., gt=0)


class CartItemUpdate(BaseModel):
    quantity: float = Field(..., gt=0)


class CartItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    image_url: Optional[str] = None
    price: float
    price_unit: str
    quantity: float
    quantity_unit: str
    available_quantity: float
    availability_status: str
    line_total: float
    farmer_id: int
    farmer_name: str
    farmer_location: str
    is_verified_farmer: bool
    is_in_stock: bool


class CartOut(BaseModel):
    id: int
    items: List[CartItemOut]
    total_items: int
    subtotal_amount: float
    final_amount: float


class CheckoutRequest(BaseModel):
    delivery_name: str = Field(..., min_length=2, max_length=120)
    delivery_mobile: str = Field(..., min_length=8, max_length=20)
    delivery_state: str = Field(..., min_length=2, max_length=100)
    delivery_district: str = Field(..., min_length=2, max_length=100)
    delivery_address: str = Field(..., min_length=5, max_length=500)
    delivery_notes: Optional[str] = Field(None, max_length=500)
    payment_method: Literal["cod", "offline"] = "cod"
    idempotency_key: Optional[str] = Field(None, max_length=100)


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    product_name_snapshot: str
    unit_price_snapshot: float
    price_unit_snapshot: str
    quantity: float
    quantity_unit_snapshot: str
    line_total: float
    image_url: Optional[str] = None


class OrderStatusHistoryOut(BaseModel):
    id: int
    status: str
    changed_by: int
    changed_by_name: str
    notes: Optional[str] = None
    created_at: datetime


class OrderOut(BaseModel):
    id: int
    order_number: str
    customer_id: int
    customer_name: str
    farmer_id: int
    farmer_name: str
    farmer_location: str
    delivery_name: str
    delivery_mobile: str
    delivery_state: str
    delivery_district: str
    delivery_address: str
    delivery_notes: Optional[str] = None
    payment_method: str
    payment_status: str
    subtotal_amount: float
    total_amount: float
    status: str
    rejection_reason: Optional[str] = None
    cancellation_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemOut]
    status_history: List[OrderStatusHistoryOut]


class OrderStatusUpdateRequest(BaseModel):
    status: Literal["accepted", "rejected", "processing", "shipped", "delivered", "cancelled"]
    reason: Optional[str] = Field(None, max_length=500)
    notes: Optional[str] = Field(None, max_length=500)
