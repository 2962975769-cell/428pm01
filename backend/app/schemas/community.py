from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

class PostBase(BaseModel):
    title: str = Field(..., max_length=200)
    content: str
    images: List[str] = []
    videos: List[str] = []
    tags: List[str] = []
    category: Optional[str] = Field(None, max_length=50)
    is_published: bool = True
    language: str = "zh-CN"
    pet_id: Optional[int] = None

    class Config:
        from_attributes = True

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    images: Optional[List[str]] = None
    videos: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = Field(None, max_length=50)
    is_published: Optional[bool] = None

    class Config:
        from_attributes = True

class PostResponse(PostBase):
    id: int
    user_id: int
    view_count: int
    like_count: int
    comment_count: int
    share_count: int
    author: Optional[dict] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class CommentBase(BaseModel):
    content: str
    images: List[str] = []
    parent_id: Optional[int] = None

    class Config:
        from_attributes = True

class CommentCreate(CommentBase):
    pass

class CommentResponse(CommentBase):
    id: int
    post_id: int
    user_id: int
    like_count: int
    is_approved: bool
    is_deleted: bool
    author: Optional[dict] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
