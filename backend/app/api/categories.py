"""
Category API routes
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Category
from app.schemas.schemas import CategoryCreate, CategoryResponse
from app.api.auth import get_current_user

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=List[CategoryResponse])
def list_categories(
    include_children: bool = Query(False, description="Include child categories"),
    db: Session = Depends(get_db)
):
    """List all categories (optionally as tree)"""
    if include_children:
        # Get top-level categories with their children
        categories = db.query(Category).filter(
            Category.parent_id.is_(None),
            Category.is_active == True
        ).order_by(Category.sort_order).all()
    else:
        # Get all categories flat
        categories = db.query(Category).filter(
            Category.is_active == True
        ).order_by(Category.sort_order).all()
    
    return categories


@router.get("/{slug}", response_model=CategoryResponse)
def get_category(slug: str, db: Session = Depends(get_db)):
    """Get a single category by slug"""
    category = db.query(Category).filter(Category.slug == slug).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return category


@router.post("", response_model=CategoryResponse)
def create_category(
    category_data: CategoryCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new category (admin only)"""
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Check if slug already exists
    existing = db.query(Category).filter(Category.slug == category_data.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug already exists"
        )
    
    category = Category(
        name=category_data.name,
        slug=category_data.slug,
        description=category_data.description,
        icon=category_data.icon,
        parent_id=category_data.parent_id,
        sort_order=category_data.sort_order,
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    
    return category


@router.put("/{slug}", response_model=CategoryResponse)
def update_category(
    slug: str,
    category_data: CategoryCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a category (admin only)"""
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    category = db.query(Category).filter(Category.slug == slug).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    category.name = category_data.name
    category.description = category_data.description
    category.icon = category_data.icon
    category.sort_order = category_data.sort_order
    
    db.commit()
    db.refresh(category)
    
    return category


@router.delete("/{slug}")
def delete_category(
    slug: str,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a category (admin only)"""
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    category = db.query(Category).filter(Category.slug == slug).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Soft delete
    category.is_active = False
    db.commit()
    
    return {"message": "Category deleted successfully"}