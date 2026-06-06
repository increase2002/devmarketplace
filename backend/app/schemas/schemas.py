"""
Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


# ============= Auth Schemas =============

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    nickname: str = Field(min_length=1, max_length=50)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    bio: Optional[str] = None
    store_name: Optional[str] = None


class UserResponse(BaseModel):
    id: str
    email: str
    nickname: str
    avatar: Optional[str] = None
    role: str
    bio: Optional[str] = None
    store_name: Optional[str] = None
    total_sales: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


# ============= Category Schemas =============

class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    slug: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None
    icon: Optional[str] = None
    parent_id: Optional[str] = None
    sort_order: int = 0


class CategoryResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: Optional[str] = None
    icon: Optional[str] = None
    parent_id: Optional[str] = None
    sort_order: int
    children: List["CategoryResponse"] = []

    class Config:
        from_attributes = True


# ============= Tag Schemas =============

class TagCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    category: Optional[str] = None


class TagResponse(BaseModel):
    id: str
    name: str
    slug: str
    category: Optional[str] = None
    usage_count: int = 0

    class Config:
        from_attributes = True


# ============= Asset Schemas =============

class AssetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    long_description: Optional[str] = None
    category_id: str
    asset_type: List[str] = []
    transaction_modes: List[str] = []
    price_type: List[str] = []
    pricing_config: Optional[dict] = None
    preview_images: List[str] = []
    demo_url: Optional[str] = None
    license_type: Optional[str] = None
    license_url: Optional[str] = None


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    long_description: Optional[str] = None
    category_id: Optional[str] = None
    asset_type: Optional[List[str]] = None
    transaction_modes: Optional[List[str]] = None
    price_type: Optional[List[str]] = None
    pricing_config: Optional[dict] = None
    preview_images: Optional[List[str]] = None
    demo_url: Optional[str] = None
    license_type: Optional[str] = None
    license_url: Optional[str] = None


class AssetVersionCreate(BaseModel):
    version: str = Field(min_length=1, pattern=r"^\d+\.\d+\.\d+$")
    changelog: Optional[str] = None


class AssetVersionResponse(BaseModel):
    id: str
    asset_id: str
    version: str
    changelog: Optional[str] = None
    file_url: str
    file_size: Optional[int] = None
    file_hash: Optional[str] = None
    test_result: Optional[str] = None
    status: str
    created_at: datetime
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AssetResponse(BaseModel):
    id: str
    seller_id: str
    name: str
    slug: str
    description: str
    long_description: Optional[str] = None
    category_id: str
    asset_type: List[str] = []
    transaction_modes: List[str] = []
    price_type: List[str] = []
    pricing_config: Optional[dict] = None
    status: str
    current_version: Optional[str] = None
    preview_images: List[str] = []
    demo_url: Optional[str] = None
    file_size: Optional[int] = None
    download_count: int = 0
    view_count: int = 0
    rating: Optional[float] = None
    review_count: int = 0
    license_type: Optional[str] = None
    created_at: datetime
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============= Order Schemas =============

class OrderCreate(BaseModel):
    asset_id: str


class OrderResponse(BaseModel):
    id: str
    order_number: str
    buyer_id: str
    asset_id: str
    total_amount: float
    status: str
    payment_method: Optional[str] = None
    payment_status: str
    created_at: datetime
    paid_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============= Notification Schemas =============

class NotificationResponse(BaseModel):
    id: str
    type: str
    title: str
    message: str
    status: str
    action_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ============= Error Schemas =============

class ErrorResponse(BaseModel):
    error: str
    code: Optional[str] = None


# Update forward references
CategoryResponse.model_rebuild()