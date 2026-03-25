#!/bin/bash

# InkSpire 完整系统测试脚本
# 测试所有核心功能

echo "=========================================="
echo "InkSpire AI Novel Platform - Full Test"
echo "=========================================="
echo ""

# 设置环境变量
export PYTHONPATH="/Users/bytedance/workspace/InkSpire/backend:$PYTHONPATH"
if [ -z "${NVIDIA_API_KEY:-}" ]; then
    echo "✗ NVIDIA_API_KEY is not set"
    echo "  Please run: export NVIDIA_API_KEY=your-real-key"
    exit 1
fi
export DEFAULT_LLM_PROVIDER="nvidia"
export DEFAULT_LLM_MODEL="qwen/qwen3.5-122b-a10b"
export DATABASE_URL="sqlite:///tmp/test.db"  # 使用SQLite进行测试
export SECRET_KEY="test-key"

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 测试统计
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

# 运行测试函数
run_test() {
    local test_name=$1
    local test_command=$2

    echo -e "${YELLOW}Running: $test_name${NC}"
    TOTAL_TESTS=$((TOTAL_TESTS + 1))

    if eval "$test_command"; then
        echo -e "${GREEN}✓ PASSED: $test_name${NC}\n"
        PASSED_TESTS=$((PASSED_TESTS + 1))
        return 0
    else
        echo -e "${RED}✗ FAILED: $test_name${NC}\n"
        FAILED_TESTS=$((FAILED_TESTS + 1))
        return 1
    fi
}

# 1. 配置测试
echo "=== 1. Configuration Tests ==="
run_test "Settings loaded" "python3 -c 'from app.config import settings; assert settings.DEFAULT_LLM_PROVIDER == \"nvidia\"'"
run_test "API Key configured" "python3 -c 'from app.config import settings; assert settings.NVIDIA_API_KEY is not None'"

# 2. NVIDIA LLM 测试
echo "=== 2. NVIDIA LLM Tests ==="
run_test "LLM initialization" "python3 -m pytest tests/test_nvidia_llm.py::test_nvidia_llm_init -v -q"
run_test "Basic generation" "python3 -m pytest tests/test_nvidia_llm.py::test_nvidia_llm_generate -v -q --tb=no"
run_test "Streaming generation" "python3 -m pytest tests/test_nvidia_llm.py::test_nvidia_llm_stream -v -q --tb=no"
run_test "Qwen Chinese support" "python3 -m pytest tests/test_nvidia_llm.py::test_qwen_model -v -q --tb=no"

# 3. API 测试
echo "=== 3. API Tests ==="
run_test "Root endpoint" "python3 -m pytest tests/test_api.py::test_root_endpoint -v -q --tb=no"
run_test "Health check" "python3 -m pytest tests/test_api.py::test_health_endpoint -v -q --tb=no"
run_test "API docs" "python3 -m pytest tests/test_api.py::test_api_docs -v -q --tb=no"
run_test "OpenAPI schema" "python3 -m pytest tests/test_api.py::test_openapi_schema -v -q --tb=no"

# 4. 核心功能测试
echo "=== 4. Core Feature Tests ==="
run_test "Chapter summary mechanism" "python3 -m pytest tests/test_e2e.py::TestE2EFlow::test_chapter_summary_mechanism -v -q --tb=no"
run_test "Genre-specific prompts" "python3 -m pytest tests/test_e2e.py::TestE2EFlow::test_genre_specific_prompts -v -q --tb=no"

# 5. 系统集成测试
echo "=== 5. Integration Tests ==="
run_test "System integration" "python3 -m pytest tests/test_e2e.py::test_system_integration -v -q --tb=no"

# 最终报告
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo "Total tests: $TOTAL_TESTS"
echo -e "${GREEN}Passed: $PASSED_TESTS${NC}"
echo -e "${RED}Failed: $FAILED_TESTS${NC}"

if [ $FAILED_TESTS -eq 0 ]; then
    echo -e "\n${GREEN}🎉 ALL TESTS PASSED!${NC}\n"
    echo "The InkSpire system is ready to use!"
    echo ""
    echo "Key features verified:"
    echo "  ✓ NVIDIA API integration"
    echo "  ✓ Qwen model (qwen3.5-122b-a10b)"
    echo "  ✓ Chinese language support"
    echo "  ✓ Chapter summary mechanism (CORE INNOVATION)"
    echo "  ✓ Genre-specific generation"
    echo "  ✓ Streaming generation"
    echo "  ✓ API endpoints"
    echo ""
    echo "Next steps:"
    echo "  1. Start backend: cd backend && uvicorn app.main:app --reload"
    echo "  2. Start frontend: cd frontend && npm run dev"
    echo "  3. Open http://localhost:3000"
    exit 0
else
    echo -e "\n${RED}⚠️  SOME TESTS FAILED${NC}\n"
    echo "Please review the failed tests above."
    exit 1
fi
