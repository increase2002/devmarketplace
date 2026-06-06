"""
Asset API routes
"""
import re
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Asset, AssetTag, Tag, Category, AssetStatus, User
from app.schemas.schemas import AssetCreate, AssetUpdate, AssetResponse
from app.api.auth import get_current_user

router = APIRouter(prefix="/api/assets", tags=["assets"])


def generate_asset_slug(name: str) -> str:
    """Generate a URL-safe unique slug from asset name"""
    slug = name.lower().strip()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_-]+', '-', slug)
    slug = re.sub(r'^-+|-+$', '', slug)
    # Add random suffix to avoid collision
    suffix = ''.join(str(datetime.utcnow().timestamp()).split('.')[-2:])
    return f"{slug}-{suffix[:6]}"


@router.get("", response_model=List[AssetResponse])
def list_assets(
    category: Optional[str] = Query(None, description="Filter by category slug"),
    status: Optional[str] = Query("PUBLISHED", description="Filter by status"),
    seller_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List assets with optional filters"""
    query = db.query(Asset)
    
    if status:
        query = query.filter(Asset.status == status)
    if category:
        cat = db.query(Category).filter(Category.slug == category).first()
        if cat:
            query = query.filter(Asset.category_id == cat.id)
    if seller_id:
        query = query.filter(Asset.seller_id == seller_id)
    
    # Exclude soft-deleted
    query = query.filter(Asset.deleted_at.is_(None))
    
    assets = query.order_by(Asset.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    return assets


@router.get("/{slug}", response_model=AssetResponse)
def get_asset(slug: str, db: Session = Depends(get_db)):
    """Get a single asset by slug and increment view count"""
    asset = db.query(Asset).filter(
        Asset.slug == slug,
        Asset.deleted_at.is_(None)
    ).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    # Increment view count
    asset.view_count += 1
    db.commit()
    
    return asset


@router.post("", response_model=AssetResponse)
def create_asset(
    asset_data: AssetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new asset (draft)"""
    # Verify category exists
    category = db.query(Category).filter(Category.id == asset_data.category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category"
        )
    
    slug = generate_asset_slug(asset_data.name)
    
    asset = Asset(
        seller_id=current_user.id,
        name=asset_data.name,
        slug=slug,
        description=asset_data.description,
        long_description=asset_data.long_description,
        category_id=asset_data.category_id,
        asset_type=asset_data.asset_type,
        transaction_modes=asset_data.transaction_modes,
        price_type=asset_data.price_type,
        pricing_config=asset_data.pricing_config,
        preview_images=asset_data.preview_images,
        demo_url=asset_data.demo_url,
        license_type=asset_data.license_type,
        license_url=asset_data.license_url,
        status=AssetStatus.DRAFT,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    
    return asset


@router.put("/{slug}", response_model=AssetResponse)
def update_asset(
    slug: str,
    asset_data: AssetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an asset (owner only)"""
    asset = db.query(Asset).filter(Asset.slug == slug).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    if asset.seller_id != current_user.id and current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this asset"
        )
    
    # Update fields if provided
    if asset_data.name is not None:
        asset.name = asset_data.name
    if asset_data.description is not None:
        asset.description = asset_data.description
    if asset_data.long_description is not None:
        asset.long_description = asset_data.long_description
    if asset_data.category_id is not None:
        asset.category_id = asset_data.category_id
    if asset_data.asset_type is not None:
        asset.asset_type = asset_data.asset_type
    if asset_data.transaction_modes is not None:
        asset.transaction_modes = asset_data.transaction_modes
    if asset_data.price_type is not None:
        asset.price_type = asset_data.price_type
    if asset_data.pricing_config is not None:
        asset.pricing_config = asset_data.pricing_config
    if asset_data.preview_images is not None:
        asset.preview_images = asset_data.preview_images
    if asset_data.demo_url is not None:
        asset.demo_url = asset_data.demo_url
    if asset_data.license_type is not None:
        asset.license_type = asset_data.license_type
    
    asset.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(asset)
    
    return asset


@router.post("/{slug}/submit", response_model=AssetResponse)
def submit_for_review(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit asset for review (move from DRAFT to PENDING_REVIEW)"""
    asset = db.query(Asset).filter(Asset.slug == slug).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    if asset.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    if asset.status != AssetStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only DRAFT assets can be submitted for review"
        )
    
    asset.status = AssetStatus.PENDING_REVIEW
    asset.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(asset)
    
    return asset


@router.delete("/{slug}")
def delete_asset(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Soft delete an asset (owner only)"""
    asset = db.query(Asset).filter(Asset.slug == slug).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    if asset.seller_id != current_user.id and current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this asset"
        )
    
    asset.deleted_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Asset deleted successfully"}