#!/bin/bash

# InkSpire Backend 启动脚本 - 完整配置
cd /Users/bytedance/workspace/InkSpire/backend

# 设置环境变量
export PYTHONPATH="/Users/bytedance/workspace/InkSpire/backend:$PYTHONPATH"
export DATABASE_URL="sqlite+aiosqlite:///Users/bytedance/workspace/InkSpire/backend/data/inkspire.db"
export NVIDIA_API_KEY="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"
export DEFAULT_LLM_PROVIDER="nvidia"
export DEFAULT_LLM_MODEL="qwen/qwen3.5-122b-a10b"
export SECRET_KEY="inkspire-dev-key-2024"
export CORS_ORIGINS="http://localhost:3000"

# 创建数据库目录
mkdir -p data

# 显示配置
echo "🚀 Starting InkSpire Backend..."
echo "Database: $DATABASE_URL"
echo "API Provider: $DEFAULT_LLM_PROVIDER"
echo "Model: $DEFAULT_LLM_MODEL"
echo ""

# 启动服务器
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
