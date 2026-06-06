"""
Tag API routes
"""
import re
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Tag, AssetTag
from app.schemas.schemas import TagCreate, TagResponse
from app.api.auth import get_current_user

router = APIRouter(prefix="/api/tags", tags=["tags"])


def generate_tag_slug(name: str) -> str:
    """Generate a URL-safe slug from tag name"""
    slug = name.lower().strip()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_-]+', '-', slug)
    slug = re.sub(r'^-+|-+$', '', slug)
    return slug


@router.get("", response_model=List[TagResponse])
def list_tags(
    search: str = Query(None, description="Search by name"),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List tags, optionally filtered by search query"""
    query = db.query(Tag)
    
    if search:
        query = query.filter(Tag.name.ilike(f"%{search}%"))
    
    tags = query.order_by(Tag.usage_count.desc()).limit(limit).all()
    return tags


@router.post("", response_model=TagResponse)
def create_tag(
    tag_data: TagCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new tag"""
    slug = generate_tag_slug(tag_data.name)
    
    # Check if already exists
    existing = db.query(Tag).filter(Tag.slug == slug).first()
    if existing:
        return existing
    
    tag = Tag(
        name=tag_data.name,
        slug=slug,
        category=tag_data.category,
    )
    db.add(tag)
    db.commit()
    db.refresh(tag)
    
    return tag


@router.get("/popular", response_model=List[TagResponse])
def get_popular_tags(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get most popular tags by usage count"""
    tags = db.query(Tag).order_by(Tag.usage_count.desc()).limit(limit).all()
    return tags