#!/bin/bash
# Initialize the database with tables and seed data

cd /root/devmarketplace/backend

# Set environment
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/devmarketplace"

echo "Creating database tables..."
python3 -c "
from app.core.database import engine, Base
from app.models.models import (
    User, Session, Category, Tag, Asset, AssetTag, 
    AssetVersion, Order, Review, Favorite, SandboxRun, Notification
)

# Import all models to register them with Base
Base.metadata.create_all(bind=engine)
print('Tables created successfully!')
"

echo "Seeding initial data..."
python3 -c "
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.models import Category, Tag, User
from datetime import datetime

db = SessionLocal()

# Create categories
categories = [
    {'name': 'AI Agent', 'slug': 'ai-agent', 'icon': '🤖', 'description': 'Intelligent agents and workflows', 'sort_order': 1},
    {'name': 'Prompt', 'slug': 'prompt', 'icon': '💬', 'description': 'Chat, image, and video prompts', 'sort_order': 2},
    {'name': 'Code Snippet', 'slug': 'code-snippet', 'icon': '📝', 'description': 'Reusable code library', 'sort_order': 3},
    {'name': 'API Service', 'slug': 'api-service', 'icon': '🔌', 'description': 'Packaged API functionality', 'sort_order': 4},
    {'name': 'Model Config', 'slug': 'model-config', 'icon': '⚙️', 'description': 'LLM and fine-tune configs', 'sort_order': 5},
]

for cat_data in categories:
    existing = db.query(Category).filter(Category.slug == cat_data['slug']).first()
    if not existing:
        cat = Category(**cat_data)
        db.add(cat)
        print(f'Created category: {cat_data[\"name\"]}')

# Create tags
tags = [
    {'name': 'GPT-4', 'slug': 'gpt-4', 'category': 'model'},
    {'name': 'Claude', 'slug': 'claude', 'category': 'model'},
    {'name': 'Python', 'slug': 'python', 'category': 'language'},
    {'name': 'JavaScript', 'slug': 'javascript', 'category': 'language'},
    {'name': 'Translation', 'slug': 'translation', 'category': 'use-case'},
    {'name': 'Code Generation', 'slug': 'code-generation', 'category': 'use-case'},
    {'name': 'Image Generation', 'slug': 'image-generation', 'category': 'use-case'},
    {'name': 'Chatbot', 'slug': 'chatbot', 'category': 'use-case'},
]

for tag_data in tags:
    existing = db.query(Tag).filter(Tag.slug == tag_data['slug']).first()
    if not existing:
        tag = Tag(**tag_data)
        db.add(tag)
        print(f'Created tag: {tag_data[\"name\"]}')

# Create admin user
existing_admin = db.query(User).filter(User.email == 'admin@devmarketplace.local').first()
if not existing_admin:
    admin = User(
        email='admin@devmarketplace.local',
        password_hash=get_password_hash('admin123'),
        nickname='Admin',
        role='ADMIN',
    )
    db.add(admin)
    print('Created admin user: admin@devmarketplace.local / admin123')

db.commit()
db.close()
print('Seed data created successfully!')
"