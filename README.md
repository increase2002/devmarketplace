# DevMarketplace

> 开发者数字资产市场平台
>
> 技术栈：FastAPI + React + Prisma + PostgreSQL + Docker

---

## 项目结构

```
devmarketplace/
├── backend/              # Python FastAPI 后端
│   ├── app/
│   │   ├── api/         # API 路由
│   │   │   ├── auth.py
│   │   │   ├── assets.py
│   │   │   ├── categories.py
│   │   │   ├── tags.py
│   │   │   └── __init__.py
│   │   ├── core/        # 核心配置
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   ├── models/      # Prisma 模型（Python版）
│   │   │   └── models.py
│   │   ├── schemas/     # Pydantic schemas
│   │   │   ├── auth.py
│   │   │   ├── asset.py
│   │   │   └── __init__.py
│   │   └── main.py      # FastAPI 入口
│   ├── prisma/          # 数据库 Schema
│   │   └── schema.prisma
│   ├── tests/           # 测试
│   ├── Dockerfile
│   ├── requirements.txt
│   └── README.md
├── frontend/            # Vite + React 前端
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── lib/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── README.md
├── sandbox/             # 沙箱执行服务
│   ├── Dockerfile
│   ├── runner.py
│   └── policies/        # 安全策略配置
├── docker-compose.yml   # 本地开发环境
├── .env.example        # 环境变量模板
└── README.md
```

---

## 快速开始

### 前置要求

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 16+

### 本地开发

```bash
# 1. 克隆项目
git clone <repo-url>
cd devmarketplace

# 2. 启动基础设施（PostgreSQL + Redis + MinIO）
docker compose up -d

# 3. 设置后端
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 4. 设置数据库
cp ../.env.example .env
# 编辑 .env，填入 DATABASE_URL
npx prisma migrate dev

# 5. 启动后端
uvicorn app.main:app --reload

# 6. 设置前端（新开一个终端）
cd ../frontend
npm install
npm run dev
```

---

## 环境变量

```bash
# 数据库
DATABASE_URL="postgresql://user:password@localhost:5432/devmarketplace"

# Redis
REDIS_URL="redis://localhost:6379"

# JWT
JWT_SECRET="your-super-secret-key-change-in-production"
JWT_ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# MinIO (S3兼容对象存储)
MINIO_ENDPOINT="localhost:9000"
MINIO_ACCESS_KEY="minioadmin"
MINIO_SECRET_KEY="minioadmin"
MINIO_BUCKET="devmarketplace"

# 服务器
APP_URL="http://localhost:8000"
APP_ENV="development"  # development / production
```

---

## API 文档

启动后端后访问：http://localhost:8000/docs

---

## 部署到生产

```bash
# 1. 安装 Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# 2. 安装 Docker Compose
sudo apt-get update
sudo apt-get install docker-compose

# 3. 配置 Nginx + SSL
# ... (见部署文档)

# 4. 生产环境变量
cp .env.example .env
# 编辑生产环境变量

# 5. 启动
docker compose -f docker-compose.prod.yml up -d
```

---

## 开发说明

### 代码规范

- 后端：Black + isort + flake8
- 前端：ESLint + Prettier
- Commit 规范：Conventional Commits

### 分支策略

- `main` - 生产分支，保护状态
- `develop` - 开发分支
- `feature/*` - 功能分支
- `fix/*` - 修复分支

### 测试

```bash
# 后端测试
cd backend
pytest tests/ -v

# 前端测试
cd frontend
npm test
```

---

## 相关文档

- [沙箱架构方案](./docs/sandbox-architecture.md)
- [竞品分析](./memory/竞品深度分析.md)
- [Week 1 执行计划](./week1/执行计划.md)

---

*最后更新：2026-05-22*