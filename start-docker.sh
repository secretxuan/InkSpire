#!/bin/bash

echo "🚀 InkSpire 项目 Docker 启动脚本"
echo "================================="
echo ""

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 未运行，正在启动 Docker Desktop..."
    open -a Docker
    echo "⏳ 等待 Docker 启动..."
    sleep 15
fi

if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 启动失败，请手动启动 Docker Desktop 后重试"
    exit 1
fi

echo "✅ Docker 运行正常"
echo ""

# 进入 docker 目录
cd "$(dirname "$0")/docker"

# 检查 .env 文件
if [ ! -f .env ]; then
    echo "📝 创建 .env 文件..."
    cat > .env << 'EOF'
# Database
DATABASE_URL=postgresql+asyncpg://inkspire:inkspire_password@localhost:5432/inkspire

# Redis
REDIS_URL=redis://localhost:6379/0

# Security - IMPORTANT: Change this in production!
SECRET_KEY=inkspire-secret-key-$(date +%s)-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# LLM API Keys - Add your keys here
NVIDIA_API_KEY=your-nvidia-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key
OPENAI_API_KEY=your-openai-api-key
DEFAULT_LLM_PROVIDER=anthropic

# CORS
CORS_ORIGINS=http://localhost:3000

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
EOF
    echo "✅ .env 文件已创建"
    echo ""
    echo "⚠️  重要提示:"
    echo "   请编辑 docker/.env 文件，添加你的 API 密钥:"
    echo "   nano docker/.env"
    echo "   或"
    echo "   vim docker/.env"
    echo ""
fi

# 停止现有容器
echo "🛑 停止现有容器..."
docker-compose down 2>/dev/null || true

# 构建并启动
echo "🔨 构建并启动容器（这可能需要几分钟）..."
docker-compose up -d --build

echo ""
echo "✅ InkSpire 项目已启动!"
echo ""
echo "📋 服务信息:"
echo "   🎨 前端: http://localhost:3000"
echo "   🔧 后端: http://localhost:8000"
echo "   📚 API文档: http://localhost:8000/docs"
echo "   🗄️  数据库: localhost:5432"
echo "   🔴 Redis: localhost:6379"
echo ""
echo "📊 查看日志:"
echo "   docker-compose logs -f"
echo ""
echo "🛑 停止服务:"
echo "   docker-compose down"
echo ""
echo "🔄 重启服务:"
echo "   docker-compose restart"
echo ""
echo "🎉 享受使用 InkSpire!"
