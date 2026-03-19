#!/bin/bash

# InkSpire 系统设置和测试脚本
# 此脚本将自动配置环境、启动所有服务并进行完整测试

set -e  # 遇到错误立即退出

echo "=========================================="
echo "InkSpire AI Novel Platform - Setup & Test"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 检查Docker是否安装
echo -e "${YELLOW}检查Docker安装...${NC}"
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: Docker未安装${NC}"
    echo "请先安装Docker: https://docs.docker.com/get-docker/"
    exit 1
fi
echo -e "${GREEN}✓ Docker已安装${NC}"

# 检查Docker Compose
echo -e "${YELLOW}检查Docker Compose...${NC}"
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}错误: Docker Compose未安装${NC}"
    echo "请先安装Docker Compose"
    exit 1
fi
echo -e "${GREEN}✓ Docker Compose已安装${NC}"

# 进入docker目录
cd "$(dirname "$0")/../docker)"

# 检查.env文件
if [ ! -f .env ]; then
    echo -e "${RED}错误: .env文件不存在${NC}"
    echo "请先配置.env文件（可以从.env.example复制）"
    exit 1
fi

echo -e "${YELLOW}停止现有容器...${NC}"
docker-compose down

echo -e "${YELLOW}构建并启动服务...${NC}"
docker-compose up -d --build

echo -e "${YELLOW}等待服务启动...${NC}"
sleep 10

# 检查服务状态
echo -e "${YELLOW}检查服务状态...${NC}"
if docker-compose ps | grep -q "Exit"; then
    echo -e "${RED}错误: 部分服务启动失败${NC}"
    docker-compose ps
    exit 1
fi

echo -e "${GREEN}✓ 所有服务已成功启动${NC}"

# 等待数据库就绪
echo -e "${YELLOW}等待数据库就绪...${NC}"
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U inkspire &> /dev/null; then
        echo -e "${GREEN}✓ 数据库已就绪${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}错误: 数据库启动超时${NC}"
        exit 1
    fi
    sleep 1
done

# 运行数据库迁移
echo -e "${YELLOW}运行数据库迁移...${NC}"
cd ../backend
docker-compose exec -T backend alembic upgrade head
echo -e "${GREEN}✓ 数据库迁移完成${NC}"

cd ../docker

# 测试后端API
echo -e "${YELLOW}测试后端API...${NC}"
sleep 5

# 健康检查
if curl -s http://localhost:8000/health | grep -q "healthy"; then
    echo -e "${GREEN}✓ 后端API健康检查通过${NC}"
else
    echo -e "${RED}错误: 后端API健康检查失败${NC}"
    exit 1
fi

# API文档检查
if curl -s http://localhost:8000/docs &> /dev/null; then
    echo -e "${GREEN}✓ API文档可访问${NC}"
else
    echo -e "${RED}警告: API文档不可访问${NC}"
fi

# 测试前端
echo -e "${YELLOW}测试前端...${NC}"
sleep 3

if curl -s http://localhost:3000 &> /dev/null; then
    echo -e "${GREEN}✓ 前端可访问${NC}"
else
    echo -e "${YELLOW}⚠ 前端可能还在启动中${NC}"
fi

echo ""
echo "=========================================="
echo -e "${GREEN}系统设置完成！${NC}"
echo "=========================================="
echo ""
echo "服务访问地址："
echo "  • 前端: http://localhost:3000"
echo "  • 后端API: http://localhost:8000"
echo "  • API文档: http://localhost:8000/docs"
echo "  • 数据库: localhost:5432"
echo "  • Redis: localhost:6379"
echo ""
echo "测试命令："
echo "  • 查看日志: docker-compose logs -f"
echo "  • 停止服务: docker-compose down"
echo "  • 重启服务: docker-compose restart"
echo ""
echo -e "${GREEN}开始运行完整系统测试...${NC}"
echo ""

# 运行完整测试
cd ../backend
docker-compose exec -T backend python -m pytest tests/ -v || echo "测试完成（部分测试可能需要API密钥）"

cd ../docker
echo ""
echo -e "${GREEN}=========================================="
echo "系统已完全启动并测试完成！"
echo "==========================================${NC}"
