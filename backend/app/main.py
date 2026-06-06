"""
FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import auth, categories, tags, assets

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Developer Digital Asset Marketplace API",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(tags.router)
app.include_router(assets.router)


@app.get("/")
def root():
    return {"message": "DevMarketplace API", "version": settings.app_version}


@app.get("/health")
def health_check():
    return {"status": "healthy"}