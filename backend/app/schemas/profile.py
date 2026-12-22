from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class FarmerProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=120)
    mobile_number: Optional[str] = Field(None, min_length=8, max_length=20)
    state: Optional[str] = Field(None, min_length=2, max_length=100)
    district: Optional[str] = Field(None, min_length=2, max_length=100)
    village: Optional[str] = Field(None, min_length=2, max_length=120)
    farm_address: Optional[str] = Field(None, min_length=5, max_length=500)
    bio: Optional[str] = Field(None, max_length=1000)


class FarmerProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    mobile_number: str
    state: str
    district: str
    village: str
    farm_address: str
    profile_image_url: Optional[str] = None
    bio: Optional[str] = None
    verification_status: str
    is_verified: bool
    average_rating: float
    total_reviews: int
    created_at: datetime


class PublicFarmerOut(BaseModel):
    user_id: int
    full_name: str
    state: str
    district: str
    village: str
    profile_image_url: Optional[str] = None
    bio: Optional[str] = None
    is_verified: bool
    verification_status: str
    average_rating: float
    total_reviews: int
    available_products_count: int = 0


class CustomerProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=120)
    mobile_number: Optional[str] = Field(None, min_length=8, max_length=20)
    state: Optional[str] = Field(None, min_length=2, max_length=100)
    district: Optional[str] = Field(None, min_length=2, max_length=100)
    address: Optional[str] = Field(None, min_length=5, max_length=500)


class CustomerProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    mobile_number: str
    state: str
    district: str
    address: str
    profile_image_url: Optional[str] = None
    created_at: datetime


class VerificationOut(BaseModel):
    id: Optional[int] = None
    farmer_profile_id: int
    farmer_user_id: int
    farmer_name: str
    mobile_number: str
    farm_location: str
    village: str
    district: str
    farming_experience: str
    type_of_farming: str
    has_identity_document: bool
    identity_document_mime: Optional[str] = None
    has_land_1b_document: bool = False
    land_1b_document_mime: Optional[str] = None
    farm_photo_urls: List[str] = []
    status: str
    rejection_reason: Optional[str] = None
    admin_notes: Optional[str] = None
    submitted_at: Optional[datetime] = None
    reviewed_at: Optional[datetime] = None


class VerificationDecisionRequest(BaseModel):
    action: Literal["approve", "reject"]
    rejection_reason: Optional[str] = Field(None, max_length=1000)
    admin_notes: Optional[str] = Field(None, max_length=1000)


class FarmerDashboardStats(BaseModel):
    total_products: int
    available_products: int
    pending_orders: int
    accepted_orders: int
    completed_orders: int
    total_sales: float
    verification_status: str
    is_verified: bool
