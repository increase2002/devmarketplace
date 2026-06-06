"""
SQLAlchemy database models
"""
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import (
    Boolean, Column, DateTime, Enum, ForeignKey, 
    Integer, Numeric, String, Text, JSON, UniqueConstraint,
    Index
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class UserRole(str, PyEnum):
    USER = "USER"
    ADMIN = "ADMIN"
    SELLER = "SELLER"


class AssetStatus(str, PyEnum):
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    TESTING = "TESTING"
    APPROVED = "APPROVED"
    PUBLISHED = "PUBLISHED"
    REJECTED = "REJECTED"
    ARCHIVED = "ARCHIVED"
    DEPRECATED = "DEPRECATED"


class AssetType(str, PyEnum):
    AI_AGENT = "AI_AGENT"
    PROMPT = "PROMPT"
    CODE_SNIPPET = "CODE_SNIPPET"
    API_SERVICE = "API_SERVICE"
    MODEL_CONFIG = "MODEL_CONFIG"


class TransactionMode(str, PyEnum):
    PACKAGE = "PACKAGE"
    API_SERVICE = "API_SERVICE"
    HOSTED = "HOSTED"


class PriceType(str, PyEnum):
    FREE = "FREE"
    ONE_TIME = "ONE_TIME"
    SUBSCRIPTION = "SUBSCRIPTION"
    PER_CALL = "PER_CALL"


class OrderStatus(str, PyEnum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    REFUNDED = "REFUNDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: f"usr_{datetime.utcnow().timestamp()}")
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    nickname = Column(String, nullable=False)
    avatar = Column(String, nullable=True)

    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)  # Soft delete

    bio = Column(Text, nullable=True)
    store_name = Column(String, nullable=True)
    total_sales = Column(Integer, default=0)
    total_earnings = Column(Numeric(14, 2), nullable=True)
    referral_code = Column(String, unique=True, nullable=True)

    # Relations
    assets = relationship("Asset", back_populates="seller", foreign_keys="Asset.seller_id")
    orders = relationship("Order", back_populates="buyer", foreign_keys="Order.buyer_id")
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="user")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, default=lambda: f"sess_{datetime.utcnow().timestamp()}")
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    user = relationship("User", back_populates="sessions")

    access_token = Column(String, unique=True, nullable=False)
    refresh_token = Column(String, unique=True, nullable=False)

    user_agent = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)


class Category(Base):
    __tablename__ = "categories"

    id = Column(String, primary_key=True, default=lambda: f"cat_{datetime.utcnow().timestamp()}")
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    icon = Column(String, nullable=True)

    parent_id = Column(String, ForeignKey("categories.id"), nullable=True)
    parent = relationship("Category", remote_side=[id], backref="children")

    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relations
    assets = relationship("Asset", back_populates="category")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(String, primary_key=True, default=lambda: f"tag_{datetime.utcnow().timestamp()}")
    name = Column(String, unique=True, nullable=False)
    slug = Column(String, unique=True, nullable=False)
    category = Column(String, nullable=True)
    usage_count = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relations
    assets = relationship("AssetTag", back_populates="tag")


class Asset(Base):
    __tablename__ = "assets"

    id = Column(String, primary_key=True, default=lambda: f"asset_{datetime.utcnow().timestamp()}")
    seller_id = Column(String, ForeignKey("users.id"), nullable=False)
    seller = relationship("User", foreign_keys=[seller_id], back_populates="assets")

    name = Column(String, nullable=False)
    slug = Column(String, unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    long_description = Column(Text, nullable=True)

    category_id = Column(String, ForeignKey("categories.id"), nullable=False)
    category = relationship("Category", back_populates="assets")

    asset_type = Column(JSON, default=list)  # ["AI_AGENT", "PROMPT"]
    transaction_modes = Column(JSON, default=list)  # ["PACKAGE", "API_SERVICE"]
    price_type = Column(JSON, default=list)  # ["ONE_TIME"]
    pricing_config = Column(JSON, nullable=True)

    status = Column(Enum(AssetStatus), default=AssetStatus.DRAFT)
    current_version = Column(String, default="1.0.0")

    preview_images = Column(JSON, default=list)
    demo_url = Column(String, nullable=True)

    file_url = Column(String, nullable=True)
    file_size = Column(Integer, nullable=True)
    file_hash = Column(String, nullable=True)

    download_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    rating = Column(Numeric(3, 2), nullable=True)
    review_count = Column(Integer, default=0)

    license_type = Column(String, nullable=True)
    license_url = Column(String, nullable=True)

    last_test_at = Column(DateTime, nullable=True)
    last_test_result = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = Column(DateTime, nullable=True)
    deleted_at = Column(DateTime, nullable=True)

    reviewed_at = Column(DateTime, nullable=True)
    reviewed_by = Column(String, nullable=True)
    review_note = Column(Text, nullable=True)

    __table_args__ = (
        Index("idx_assets_category_status", "category_id", "status"),
        Index("idx_assets_seller_status", "seller_id", "status"),
        Index("idx_assets_slug", "slug"),
    )

    # Relations
    versions = relationship("AssetVersion", back_populates="asset", cascade="all, delete-orphan")
    tags = relationship("AssetTag", back_populates="asset", cascade="all, delete-orphan")


class AssetTag(Base):
    __tablename__ = "asset_tags"

    asset_id = Column(String, ForeignKey("assets.id", ondelete="CASCADE"), primary_key=True)
    tag_id = Column(String, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
    
    asset = relationship("Asset", back_populates="tags")
    tag = relationship("Tag", back_populates="assets")


class AssetVersion(Base):
    __tablename__ = "asset_versions"

    id = Column(String, primary_key=True, default=lambda: f"ver_{datetime.utcnow().timestamp()}")
    asset_id = Column(String, ForeignKey("assets.id", ondelete="CASCADE"), nullable=False)
    asset = relationship("Asset", back_populates="versions")

    version = Column(String, nullable=False)
    changelog = Column(Text, nullable=True)

    file_url = Column(String, nullable=False)
    file_size = Column(Integer, nullable=True)
    file_hash = Column(String, nullable=True)

    test_report_url = Column(String, nullable=True)
    test_result = Column(String, nullable=True)

    status = Column(Enum(AssetStatus), default=AssetStatus.DRAFT)

    created_at = Column(DateTime, default=datetime.utcnow)
    published_at = Column(DateTime, nullable=True)


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=lambda: f"ord_{datetime.utcnow().timestamp()}")
    order_number = Column(String, unique=True, nullable=False)
    
    buyer_id = Column(String, ForeignKey("users.id"), nullable=False)
    buyer = relationship("User", foreign_keys=[buyer_id], back_populates="orders")

    asset_id = Column(String, ForeignKey("assets.id"), nullable=False)
    asset_version_id = Column(String, nullable=True)

    unit_price = Column(Numeric(14, 2), nullable=False)
    quantity = Column(Integer, default=1)
    total_amount = Column(Numeric(14, 2), nullable=False)
    platform_fee = Column(Numeric(14, 2), nullable=False)
    seller_amount = Column(Numeric(14, 2), nullable=False)

    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)

    payment_method = Column(String, nullable=True)
    payment_status = Column(String, default="PENDING")
    payment_id = Column(String, nullable=True)

    discount_code = Column(String, nullable=True)
    discount_amount = Column(Numeric(14, 2), nullable=True)

    subscription_id = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    paid_at = Column(DateTime, nullable=True)

    # Relations
    review = relationship("Review", back_populates="order", uselist=False)


class Review(Base):
    __tablename__ = "reviews"

    id = Column(String, primary_key=True, default=lambda: f"rev_{datetime.utcnow().timestamp()}")
    order_id = Column(String, ForeignKey("orders.id"), unique=True, nullable=False)
    order = relationship("Order", back_populates="review")

    asset_id = Column(String, ForeignKey("assets.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="reviews")

    rating = Column(Integer, nullable=False)  # 1-5
    content = Column(Text, nullable=True)

    decision = Column(String, nullable=True)
    moderated_at = Column(DateTime, nullable=True)
    moderated_by = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(String, primary_key=True, default=lambda: f"fav_{datetime.utcnow().timestamp()}")
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    user = relationship("User", back_populates="favorites")

    asset_id = Column(String, ForeignKey("assets.id", ondelete="CASCADE"), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("user_id", "asset_id"),)


class SandboxRun(Base):
    __tablename__ = "sandbox_runs"

    id = Column(String, primary_key=True, default=lambda: f"sx_{datetime.utcnow().timestamp()}")
    asset_id = Column(String, ForeignKey("assets.id"), nullable=True)
    asset_version_id = Column(String, nullable=True)
    user_id = Column(String, nullable=True)

    sandbox_image = Column(String, nullable=True)
    command = Column(Text, nullable=True)
    args = Column(JSON, nullable=True)

    result = Column(String, default="QUEUED")
    exit_code = Column(Integer, nullable=True)
    stdout = Column(Text, nullable=True)
    stderr = Column(Text, nullable=True)

    duration_ms = Column(Integer, nullable=True)
    memory_usage_mb = Column(Numeric(10, 2), nullable=True)
    cpu_usage_percent = Column(Numeric(5, 2), nullable=True)

    error_code = Column(String, nullable=True)
    error_message = Column(String, nullable=True)

    network_mode = Column(String, nullable=True)
    outbound_allowed = Column(Boolean, default=False)

    queued_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String, primary_key=True, default=lambda: f"notif_{datetime.utcnow().timestamp()}")
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)

    channels = Column(JSON, default=["IN_APP"])
    status = Column(String, default="UNREAD")

    action_url = Column(String, nullable=True)
    action_label = Column(String, nullable=True)
    reference_id = Column(String, nullable=True)
    reference_type = Column(String, nullable=True)

    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)