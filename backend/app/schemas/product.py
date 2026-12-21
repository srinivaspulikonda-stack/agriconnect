from datetime import date, datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class ProductCategoryOut(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None

    model_config = {"from_attributes": True}


class ProductCreate(BaseModel):
    category_id: int
    name: str = Field(..., min_length=2, max_length=160)
    description: str = Field(..., min_length=10, max_length=3000)
    image_url: Optional[str] = Field(None, max_length=500)
    price: float = Field(..., gt=0)
    price_unit: str = Field(default="per kg", min_length=1, max_length=40)
    available_quantity: float = Field(..., ge=0)
    quantity_unit: str = Field(default="kg", min_length=1, max_length=40)
    harvest_date: Optional[date] = None
    state: Optional[str] = Field(None, min_length=2, max_length=100)
    district: Optional[str] = Field(None, min_length=2, max_length=100)
    village: Optional[str] = Field(None, min_length=2, max_length=120)
    product_location: Optional[str] = Field(None, min_length=2, max_length=255)
    availability_status: Literal["available", "sold_out"] = "available"


class ProductUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[str] = Field(None, min_length=2, max_length=160)
    description: Optional[str] = Field(None, min_length=10, max_length=3000)
    image_url: Optional[str] = Field(None, max_length=500)
    price: Optional[float] = Field(None, gt=0)
    price_unit: Optional[str] = Field(None, min_length=1, max_length=40)
    available_quantity: Optional[float] = Field(None, ge=0)
    quantity_unit: Optional[str] = Field(None, min_length=1, max_length=40)
    harvest_date: Optional[date] = None
    state: Optional[str] = Field(None, min_length=2, max_length=100)
    district: Optional[str] = Field(None, min_length=2, max_length=100)
    village: Optional[str] = Field(None, min_length=2, max_length=120)
    product_location: Optional[str] = Field(None, min_length=2, max_length=255)
    availability_status: Optional[Literal["available", "sold_out"]] = None


class ProductFarmerSummary(BaseModel):
    user_id: int
    full_name: str
    state: str
    district: str
    village: str
    is_verified: bool
    average_rating: float
    total_reviews: int
    profile_image_url: Optional[str] = None
    bio: Optional[str] = None


class ProductOut(BaseModel):
    id: int
    farmer_id: int
    category_id: int
    category_name: str
    name: str
    description: str
    image_url: Optional[str] = None
    price: float
    price_unit: str
    available_quantity: float
    quantity_unit: str
    harvest_date: Optional[date] = None
    state: str
    district: str
    village: str
    product_location: str
    availability_status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    farmer: ProductFarmerSummary


class ProductListResponse(BaseModel):
    items: List[ProductOut]
    total: int
    page: int
    page_size: int
