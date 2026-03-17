from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
import re


# ── Tag ──────────────────────────────────────────────────────────

class TagBase(BaseModel):
    name: str

class TagCreate(TagBase):
    pass

class TagOut(TagBase):
    id: int
    slug: str
    model_config = {"from_attributes": True}


# ── User ─────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool
    is_admin: bool
    created_at: datetime
    model_config = {"from_attributes": True}

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None


# ── Author ───────────────────────────────────────────────────────

class AuthorCreate(BaseModel):
    bio: str = ""
    website: str = ""
    twitter: str = ""

class AuthorOut(BaseModel):
    id: int
    user_id: int
    bio: str
    website: str
    twitter: str
    created_at: datetime
    user: UserOut
    model_config = {"from_attributes": True}

class AuthorUpdate(BaseModel):
    bio: Optional[str] = None
    website: Optional[str] = None
    twitter: Optional[str] = None


# ── Article ──────────────────────────────────────────────────────

class ArticleCreate(BaseModel):
    title: str
    body: str
    excerpt: str = ""
    status: str = "draft"
    tag_ids: list[int] = []

    @field_validator("status")
    @classmethod
    def validate_status(cls, v):
        allowed = {"draft", "published", "archived"}
        if v not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return v

class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
    excerpt: Optional[str] = None
    status: Optional[str] = None
    tag_ids: Optional[list[int]] = None

class ArticleOut(BaseModel):
    id: int
    title: str
    slug: str
    body: str
    excerpt: str
    status: str
    views_count: int
    author_id: Optional[int]
    tags: list[TagOut]
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime]
    model_config = {"from_attributes": True}

class ArticleListOut(BaseModel):
    id: int
    title: str
    slug: str
    excerpt: str
    status: str
    views_count: int
    author_id: Optional[int]
    tags: list[TagOut]
    created_at: datetime
    published_at: Optional[datetime]
    model_config = {"from_attributes": True}


# ── Comment ──────────────────────────────────────────────────────

class CommentCreate(BaseModel):
    body: str

class CommentOut(BaseModel):
    id: int
    body: str
    is_approved: bool
    article_id: int
    user_id: int
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Auth ─────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
