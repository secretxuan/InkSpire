#!/bin/bash

# InkSpire Backend 启动脚本 - 修复版
cd /Users/bytedance/workspace/InkSpire/backend

# 创建数据库目录
mkdir -p data

# 显示配置
echo "🚀 Starting InkSpire Backend..."
echo "Database: sqlite+aiosqlite:///Users/bytedance/workspace/InkSpire/backend/data/inkspire.db"
echo "API Provider: nvidia"
echo "Model: qwen/qwen3.5-122b-a10b"
echo ""

# 使用env直接启动，确保环境变量传递
PYTHONPATH="/Users/bytedance/workspace/InkSpire/backend:$PYTHONPATH" \
DATABASE_URL="sqlite+aiosqlite:///Users/bytedance/workspace/InkSpire/backend/data/inkspire.db" \
NVIDIA_API_KEY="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" \
DEFAULT_LLM_PROVIDER="nvidia" \
DEFAULT_LLM_MODEL="qwen/qwen3.5-122b-a10b" \
SECRET_KEY="inkspire-dev-key-2024" \
CORS_ORIGINS="http://localhost:3000" \
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
