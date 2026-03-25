#!/bin/bash

# InkSpire 快速启动脚本
# 一键启动完整的AI小说生成平台

echo "=========================================="
echo "InkSpire AI Novel Platform - Quick Start"
echo "=========================================="
echo ""

# 进入后端目录
cd /Users/bytedance/workspace/InkSpire/backend

# 设置环境变量
export PYTHONPATH="/Users/bytedance/workspace/InkSpire/backend:$PYTHONPATH"
if [ -z "${NVIDIA_API_KEY:-}" ]; then
    echo "✗ NVIDIA_API_KEY is not set"
    echo "  Please run: export NVIDIA_API_KEY=your-real-key"
    exit 1
fi
export DEFAULT_LLM_PROVIDER="nvidia"
export DEFAULT_LLM_MODEL="qwen/qwen3.5-122b-a10b"
export SECRET_KEY="inkspire-dev-key"
export CORS_ORIGINS="http://localhost:3000"

echo "🔧 Configuration loaded:"
echo "  - API Provider: NVIDIA"
echo "  - Model: Qwen/Qwen3.5-122b-A10B"
echo "  - API Key: ${NVIDIA_API_KEY:0:20}..."
echo ""

# 检查端口
echo "🔍 Checking ports..."
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  Port 8000 already in use"
    echo "   Stop the existing service or use a different port"
    exit 1
fi

if lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  Port 3000 already in use"
    echo "   Stop the existing service or use a different port"
    exit 1
fi

echo "✓ Ports available"
echo ""

# 启动后端
echo "🚀 Starting backend server..."
echo "   API: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""

# 在后台启动后端
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# 等待后端启动
echo "⏳ Waiting for backend to start..."
sleep 5

# 检查后端是否启动成功
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✓ Backend started successfully (PID: $BACKEND_PID)"
else
    echo "✗ Backend failed to start"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo ""

# 启动前端
echo "🎨 Starting frontend..."
cd /Users/bytedance/workspace/InkSpire/frontend

# 检查node_modules
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

echo "   Frontend: http://localhost:3000"
echo ""

# 启动前端开发服务器
npm run dev &
FRONTEND_PID=$!

echo ""
echo "=========================================="
echo "🎉 InkSpire is now running!"
echo "=========================================="
echo ""
echo "Services:"
echo "  • Backend API:  http://localhost:8000"
echo "  • Frontend:     http://localhost:3000"
echo "  • API Docs:     http://localhost:8000/docs"
echo ""
echo "Process IDs:"
echo "  • Backend:  $BACKEND_PID"
echo "  • Frontend: $FRONTEND_PID"
echo ""
echo "To stop all services:"
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "Or press Ctrl+C to stop this script (services will continue running)"
echo ""

# 保持脚本运行
wait
