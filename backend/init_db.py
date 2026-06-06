"""
Initialize database: create tables + seed data
Run once: python init_db.py
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, SessionLocal, init_db
from app.core.security import get_password_hash
from app.models.models import (
    User, Category, Tag, Asset, AssetVersion,
    UserRole, AssetStatus, PriceType
)


def seed_categories(db):
    """Create default categories"""
    categories = [
        {
            "name": "AI Agent",
            "slug": "ai-agent",
            "description": "Intelligent agents and workflows for automation",
            "icon": "🤖",
            "sort_order": 1,
        },
        {
            "name": "Prompt Templates",
            "slug": "prompt",
            "description": "Chat, image, and video prompts",
            "icon": "💬",
            "sort_order": 2,
        },
        {
            "name": "Code Snippets",
            "slug": "code-snippet",
            "description": "Reusable code library and functions",
            "icon": "📝",
            "sort_order": 3,
        },
        {
            "name": "API Services",
            "slug": "api-service",
            "description": "Packaged API functionality",
            "icon": "🔌",
            "sort_order": 4,
        },
        {
            "name": "Model Configs",
            "slug": "model-config",
            "description": "LLM and fine-tune configurations",
            "icon": "⚙️",
            "sort_order": 5,
        },
    ]

    for cat_data in categories:
        existing = db.query(Category).filter(Category.slug == cat_data["slug"]).first()
        if not existing:
            cat = Category(**cat_data)
            db.add(cat)

    db.commit()
    print(f"✅ Created {len(categories)} categories")


def seed_tags(db):
    """Create default tags"""
    tags = [
        {"name": "GPT-4", "slug": "gpt-4", "category": "model"},
        {"name": "Claude", "slug": "claude", "category": "model"},
        {"name": "Midjourney", "slug": "midjourney", "category": "model"},
        {"name": "Python", "slug": "python", "category": "language"},
        {"name": "JavaScript", "slug": "javascript", "category": "language"},
        {"name": "客服", "slug": "customer-service", "category": "use-case"},
        {"name": "数据分析", "slug": "data-analysis", "category": "use-case"},
        {"name": "内容创作", "slug": "content-creation", "category": "use-case"},
        {"name": "免费", "slug": "free", "category": "pricing"},
        {"name": "付费", "slug": "paid", "category": "pricing"},
    ]

    for tag_data in tags:
        existing = db.query(Tag).filter(Tag.slug == tag_data["slug"]).first()
        if not existing:
            tag = Tag(**tag_data)
            db.add(tag)

    db.commit()
    print(f"✅ Created {len(tags)} tags")


def seed_test_user(db):
    """Create a test seller account"""
    existing = db.query(User).filter(User.email == "test@example.com").first()
    if existing:
        print("✅ Test user already exists")
        return existing

    user = User(
        email="test@example.com",
        password_hash=get_password_hash("password123"),
        nickname="TestSeller",
        role=UserRole.SELLER,
        store_name="龙大的小店",
        bio="这是一个测试卖家账号",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print("✅ Created test user: test@example.com / password123")
    return user


def seed_sample_assets(db, seller):
    """Create sample assets for demo"""
    ai_agent_cat = db.query(Category).filter(Category.slug == "ai-agent").first()
    prompt_cat = db.query(Category).filter(Category.slug == "prompt").first()
    code_cat = db.query(Category).filter(Category.slug == "code-snippet").first()

    assets_data = [
        {
            "name": "智能客服机器人",
            "slug": "smart-customer-service-bot",
            "description": "基于 GPT-4 的智能客服机器人，支持多轮对话、意图识别、FAQ 自动回复。开箱即用，5分钟部署。",
            "long_description": "## 功能特点\n\n- 支持多轮对话\n- 自动识别用户意图\n- 内置 FAQ 知识库\n- 支持微信/飞书/网站接入\n\n## 适用场景\n\n- 电商客服\n- 在线教育\n- 企业内部问答",
            "category_id": ai_agent_cat.id if ai_agent_cat else None,
            "asset_type": ["AI_AGENT"],
            "transaction_modes": ["PACKAGE", "API_SERVICE"],
            "price_type": ["ONE_TIME", "SUBSCRIPTION"],
            "pricing_config": {"ONE_TIME": 299, "SUBSCRIPTION": {"MONTHLY": 49, "YEARLY": 399}},
            "status": AssetStatus.PUBLISHED,
            "preview_images": [],
            "demo_url": None,
            "download_count": 128,
            "view_count": 1024,
            "rating": 4.8,
            "review_count": 23,
            "seller_id": seller.id,
        },
        {
            "name": "小红书爆款文案 Prompt",
            "slug": "xiaohongshu-viral-copy-prompt",
            "description": "经过验证的小红书文案生成 Prompt，模仿爆款笔记风格，提高点赞和收藏率。",
            "long_description": "## 使用方法\n\n1. 复制 Prompt\n2. 粘贴到 ChatGPT / Claude\n3. 输入你的产品信息\n4. 生成多版本文案",
            "category_id": prompt_cat.id if prompt_cat else None,
            "asset_type": ["PROMPT"],
            "transaction_modes": ["PACKAGE"],
            "price_type": ["ONE_TIME"],
            "pricing_config": {"ONE_TIME": 29},
            "status": AssetStatus.PUBLISHED,
            "preview_images": [],
            "download_count": 342,
            "view_count": 2891,
            "rating": 4.6,
            "review_count": 56,
            "seller_id": seller.id,
        },
        {
            "name": "Python 爬虫工具箱",
            "slug": "python-scraper-toolkit",
            "description": "包含 10+ 常用爬虫模板，支持 Scrapy、Selenium、Requests，覆盖大多数网站类型。",
            "long_description": "## 包含模板\n\n- 静态页面爬虫\n- AJAX 动态加载爬虫\n- 登录后数据爬虫\n- 反爬虫应对策略\n- 数据清洗工具",
            "category_id": code_cat.id if code_cat else None,
            "asset_type": ["CODE_SNIPPET"],
            "transaction_modes": ["PACKAGE"],
            "price_type": ["ONE_TIME"],
            "pricing_config": {"ONE_TIME": 99},
            "status": AssetStatus.PUBLISHED,
            "preview_images": [],
            "download_count": 89,
            "view_count": 567,
            "rating": 4.5,
            "review_count": 12,
            "seller_id": seller.id,
        },
    ]

    for asset_data in assets_data:
        existing = db.query(Asset).filter(Asset.slug == asset_data["slug"]).first()
        if not existing and asset_data["category_id"]:
            asset = Asset(**asset_data)
            db.add(asset)

    db.commit()
    print(f"✅ Created {len(assets_data)} sample assets")


def seed_admin_user(db):
    """Create an admin user"""
    existing = db.query(User).filter(User.email == "admin@example.com").first()
    if not existing:
        admin = User(
            email="admin@example.com",
            password_hash=get_password_hash("admin123"),
            nickname="Admin",
            role=UserRole.ADMIN,
            store_name="平台管理",
        )
        db.add(admin)
        db.commit()
        print("✅ Created admin user: admin@example.com / admin123")
    else:
        print("✅ Admin user already exists")


def main():
    print("🚀 Initializing DevMarketplace database...")

    # Create tables
    print("📦 Creating tables...")
    init_db()
    print("✅ Tables created")

    # Create session
    db = SessionLocal()

    try:
        # Seed data
        seed_categories(db)
        seed_tags(db)
        seed_admin_user(db)
        test_user = seed_test_user(db)
        seed_sample_assets(db, test_user)

        print("\n🎉 Database initialization complete!")
        print("\n测试账号：test@example.com / password123")
        print("管理员账号：admin@example.com / admin123")
        print("\n可以启动后端了：uvicorn app.main:app --reload")

    finally:
        db.close()


if __name__ == "__main__":
    main()
