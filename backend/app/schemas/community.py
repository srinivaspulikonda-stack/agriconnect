from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class PostCategoryOut(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None
    requires_pesticide_disclaimer: bool

    model_config = {"from_attributes": True}


class CommunityPostCreate(BaseModel):
    category_id: int
    title: str = Field(..., min_length=5, max_length=220)
    description: str = Field(..., min_length=10, max_length=5000)
    image_url: Optional[str] = Field(None, max_length=500)


class CommunityPostUpdate(BaseModel):
    category_id: Optional[int] = None
    title: Optional[str] = Field(None, min_length=5, max_length=220)
    description: Optional[str] = Field(None, min_length=10, max_length=5000)
    image_url: Optional[str] = Field(None, max_length=500)


class PostCommentCreate(BaseModel):
    content: str = Field(..., min_length=2, max_length=2000)
    parent_comment_id: Optional[int] = None


class PostCommentOut(BaseModel):
    id: int
    post_id: int
    author_id: int
    author_name: str
    author_role: str
    author_is_verified: bool
    author_profile_image_url: Optional[str] = None
    parent_comment_id: Optional[int] = None
    content: str
    created_at: datetime
    replies: List["PostCommentOut"] = []


PostCommentOut.model_rebuild()


class CommunityPostOut(BaseModel):
    id: int
    author_id: int
    author_name: str
    author_location: str
    author_profile_image_url: Optional[str] = None
    author_is_verified: bool
    category_id: int
    category_name: str
    requires_pesticide_disclaimer: bool
    title: str
    description: str
    image_url: Optional[str] = None
    likes_count: int
    comments_count: int
    liked_by_me: bool = False
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CommunityPostDetailOut(CommunityPostOut):
    comments: List[PostCommentOut] = []


class ReportCreate(BaseModel):
    target_type: Literal["community_post", "post_comment", "product", "review", "user"]
    target_id: int
    reason: str = Field(..., min_length=3, max_length=200)
    details: Optional[str] = Field(None, max_length=2000)


class ReportOut(BaseModel):
    id: int
    reporter_id: int
    reporter_name: str
    target_type: str
    target_id: int
    reason: str
    details: Optional[str] = None
    status: str
    resolved_by: Optional[int] = None
    resolution_notes: Optional[str] = None
    created_at: datetime


class ReportResolveRequest(BaseModel):
    status: Literal["reviewed", "resolved", "dismissed"]
    resolution_notes: Optional[str] = Field(None, max_length=1000)
    deactivate_target: bool = False
