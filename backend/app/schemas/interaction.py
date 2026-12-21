from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ConversationStartRequest(BaseModel):
    farmer_id: int
    product_id: Optional[int] = None
    initial_message: Optional[str] = Field(None, min_length=1, max_length=2000)


class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    sender_id: int
    sender_name: str
    sender_role: str
    content: str
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime


class ConversationOut(BaseModel):
    id: int
    customer_id: int
    customer_name: str
    farmer_id: int
    farmer_name: str
    farmer_is_verified: bool
    other_party_id: int
    other_party_name: str
    other_party_role: str
    other_party_image: Optional[str] = None
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    last_message_preview: Optional[str] = None
    last_message_at: Optional[datetime] = None
    unread_count: int


class ReviewCreate(BaseModel):
    order_id: int
    product_id: int
    rating: int = Field(..., ge=1, le=5)
    description: str = Field(..., min_length=5, max_length=2000)


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    description: Optional[str] = Field(None, min_length=5, max_length=2000)


class ReviewOut(BaseModel):
    id: int
    order_id: int
    customer_id: int
    customer_name: str
    farmer_id: int
    farmer_name: str
    product_id: int
    product_name: str
    rating: int
    description: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class RatingStatsOut(BaseModel):
    average_rating: float
    total_reviews: int
    distribution: dict


class NotificationOut(BaseModel):
    id: int
    type: str
    title: str
    message: str
    link_url: Optional[str] = None
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime


class NotificationsListResponse(BaseModel):
    items: List[NotificationOut]
    unread_count: int


class AdminDashboardStats(BaseModel):
    total_farmers: int
    verified_farmers: int
    pending_verifications: int
    total_customers: int
    total_products: int
    total_orders: int
    completed_orders: int
    reported_posts: int
    pending_reports: int
