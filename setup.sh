#!/bin/bash
# DevMarketplace Setup Script for Ubuntu Server
# Run as: bash setup.sh

set -e

echo "=== DevMarketplace Setup ==="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${YELLOW}Please run as root: sudo bash setup.sh${NC}"
    exit 1
fi

echo -e "${GREEN}[1/6] Updating system...${NC}"
apt-get update && apt-get upgrade -y

echo -e "${GREEN}[2/6] Installing Docker...${NC}"
curl -fsSL https://get.docker.com | sh
systemctl start docker
systemctl enable docker
usermod -aG docker root

echo -e "${GREEN}[3/6] Installing Docker Compose...${NC}"
apt-get install -y docker-compose

echo -e "${GREEN}[4/6] Installing Node.js 18...${NC}"
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt-get install -y nodejs
node -v
npm -v

echo -e "${GREEN}[5/6] Installing Python dependencies...${NC}"
cd /root/devmarketplace/backend
pip install -r requirements.txt

echo -e "${GREEN}[6/6] Starting infrastructure...${NC}"
cd /root/devmarketplace
docker compose up -d

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL..."
sleep 5

# Initialize database
echo -e "${GREEN}Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. cd /root/devmarketplace"
echo "2. cp backend/.env.example backend/.env"
echo "3. # Edit backend/.env with your settings"
echo "4. docker compose exec postgres psql -U postgres -c \"CREATE DATABASE devmarketplace;\""
echo "5. cd backend && python -c \"from app.core.database import engine, Base; Base.metadata.create_all(bind=engine)\""
echo "6. uvicorn app.main:app --host 0.0.0.0 --port 8000 &"
echo "7. cd ../frontend && npm install && npm run dev"