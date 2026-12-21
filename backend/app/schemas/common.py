from typing import Optional
from pydantic import BaseModel


class MessageResponse(BaseModel):
    message: str


class PublicStatsResponse(BaseModel):
    registered_farmers: int
    verified_farmers: int
    available_products: int
    registered_customers: int
    completed_orders: int
