# InkSpire - AI Novel Generation Platform

**Version**: 2.0.0
**Status**: Production Ready
**License**: MIT

A revolutionary platform for creating unlimited-length novels using AI, powered by an innovative chapter summary mechanism that breaks through LLM context limitations.

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-green)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5%2B-blue)](https://www.typescriptlang.org/)

---

## 🚀 核心创新 / Core Innovation

### Chapter Summary Mechanism / 章节摘要机制

**Problem**: LLMs have limited context windows, making it impossible to generate very long novels (1M+ words) while maintaining consistency.

**Solution**: Chapter Summary Mechanism
- Generate compressed summaries alongside each chapter (1/20 to 1/100 of original length)
- Build context for new chapters using: all previous summaries + previous full chapter
- Enables unlimited novel length while maintaining narrative consistency
- Redis caching for optimal performance

**问题**: LLM上下文窗口有限，无法生成百万字小说并保持一致性。

**解决方案**: 章节摘要机制
- 每章生成压缩摘要（1/20到1/100压缩比）
- 使用前文摘要 + 上一章完整内容构建上下文
- 实现无限长度小说生成
- Redis缓存优化性能

---

## ✨ 核心功能 / Key Features

### ✅ 核心功能 / Core Features

1. **章节摘要机制 / Chapter Summary Mechanism** ⭐
   - 自动压缩章节（1/20到1/100）
   - 智能上下文构建
   - 支持百万字小说生成
   - Redis缓存优化

2. **多轮对话需求收集 / Multi-Turn Dialogue**
   - AI生成3-5个针对性问题
   - 智能后续问题
   - 支持中英文
   - LLM回退机制

3. **17种小说类型 / 17 Novel Genres**
   - 西方类型: Fantasy, Sci-Fi, Mystery, Romance, Thriller, Horror, Historical Fiction, Literary Fiction, Young Adult, Adventure
   - 中国类型: 武侠, 修仙, 玄幻, 爽文, 都市, 历史
   - 类型特定提示词和写作指南

4. **SSE流式生成 / Real-Time Streaming**
   - Server-Sent Events
   - 实时文本输出
   - 改善用户体验

5. **多LLM支持 / Multi-LLM Support**
   - Anthropic Claude
   - OpenAI (GPT-4, GPT-3.5)
   - NVIDIA (推荐，免费层)
   - 自定义OpenAI兼容API

6. **双语支持 / Bilingual Support**
   - 中文和英文界面
   - 自动语言检测
   - 类型特定翻译

7. **查询工具系统 / Query Tools System**
   - 角色追踪
   - 伏笔查询
   - 世界观设定
   - 时间线查看

8. **版本控制 / Version Control**
   - 章节编辑历史
   - 版本回滚
   - 变更追踪

---

## 🏗️ 技术架构 / Architecture

### 技术栈 / Tech Stack

#### 后端 / Backend
- **Python 3.11+** - 异步支持，类型注解
- **FastAPI 0.104+** - 现代异步Web框架
- **SQLAlchemy 2.0+** - 异步ORM
- **PostgreSQL 15** - 生产数据库
- **Redis 7** - 缓存层
- **Alembic** - 数据库迁移
- **Pydantic** - 数据验证

#### 前端 / Frontend
- **Next.js 14** - React框架 (App Router)
- **TypeScript 5+** - 类型安全
- **Tailwind CSS** - 实用CSS框架
- **shadcn/ui** - 高质量组件库
- **Zustand** - 轻量状态管理
- **Axios** - HTTP客户端

#### LLM集成 / LLM Integration
- Anthropic Claude API
- OpenAI API
- NVIDIA API (推荐)
- 自定义OpenAI兼容API

#### 认证 / Authentication
- JWT (PyJWT)
- bcrypt 密码哈希
- 自动token刷新

---

## 📁 项目结构 / Project Structure

```
InkSpire/
├── backend/                    # FastAPI后端
│   ├── app/
│   │   ├── api/v1/            # API路由
│   │   │   ├── auth.py        # 认证端点
│   │   │   ├── novels.py      # 小说管理
│   │   │   ├── generation.py  # 生成端点
│   │   │   ├── chapters.py    # 章节管理
│   │   │   ├── dialogue.py    # 对话端点
│   │   │   └── users.py       # 用户设置
│   │   ├── core/              # 核心业务逻辑 ⭐
│   │   │   ├── context_manager.py      # 章节摘要机制（核心）
│   │   │   ├── novel_generator.py      # 小说生成引擎
│   │   │   ├── prompt_engine.py        # 提示词引擎
│   │   │   ├── dialogue_manager.py     # 对话管理
│   │   │   └── editor_service.py       # 编辑服务
│   │   ├── models/            # SQLAlchemy模型
│   │   │   ├── user.py        # 用户模型
│   │   │   ├── novel.py       # 小说模型
│   │   │   ├── chapter.py     # 章节模型（含summary字段）
│   │   │   └── ...
│   │   ├── schemas/           # Pydantic模式
│   │   ├── services/llm/      # LLM抽象层
│   │   │   ├── base.py        # 基类
│   │   │   ├── claude.py      # Claude实现
│   │   │   ├── openai.py      # OpenAI实现
│   │   │   ├── nvidia.py      # NVIDIA实现
│   │   │   ├── factory.py     # 工厂类
│   │   │   └── ...
│   │   ├── db/                # 数据库配置
│   │   ├── utils/             # 工具函数
│   │   └── main.py            # FastAPI应用入口
│   ├── alembic/               # 数据库迁移
│   ├── requirements.txt
│   └── tests/                 # 测试文件
│
├── frontend/                   # Next.js前端
│   ├── src/
│   │   ├── app/               # Next.js App Router
│   │   │   ├── (pages)/       # 页面组件
│   │   │   │   ├── auth/      # 认证页面
│   │   │   │   ├── dashboard/ # 控制台
│   │   │   │   ├── novels/    # 小说页面
│   │   │   │   └── settings/  # 设置页面
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx
│   │   ├── components/        # React组件
│   │   │   ├── ui/            # shadcn/ui组件
│   │   │   └── ...
│   │   ├── lib/               # 工具库
│   │   │   ├── api.ts         # API客户端
│   │   │   ├── streaming.ts   # SSE处理 ⭐
│   │   │   ├── store.ts       # Zustand状态
│   │   │   ├── i18n.ts        # 国际化
│   │   │   └── utils.ts
│   │   └── types/             # TypeScript类型
│   │       └── index.ts
│   ├── package.json
│   └── tailwind.config.ts
│
├── docker/                     # Docker配置
│   ├── docker-compose.yml
│   ├── .env.example
│   └── .env
│
├── docs/                       # 文档
│   ├── WorkTree.md            # 文件结构文档 ⭐
│   └── 改动日志.md            # 变更日志
│
├── CLAUDE.md                   # 项目说明
└── README.md                   # 本文件
```

**详细文档**: 请查看 [docs/WorkTree.md](docs/WorkTree.md) 获取完整的文件结构说明

---

## 🔑 API密钥配置 / API Key Configuration

**重要**: 必须配置至少一个LLM API提供商才能使用AI功能

### 支持的提供商 / Supported Providers

#### 1. NVIDIA（推荐，免费层可用）
**注册**: https://build.nvidia.com/
**模型**: Qwen, Llama, Mistral等
**免费层**: 是，有速率限制

```env
NVIDIA_API_KEY=nvapi-xxx...
DEFAULT_LLM_PROVIDER=nvidia
DEFAULT_LLM_MODEL=qwen/qwen3.5-122b-a10b
```

#### 2. Anthropic Claude
**注册**: https://console.anthropic.com/
**模型**: Claude 3.5 Sonnet, Claude 3 Opus
**定价**: 按使用付费

```env
ANTHROPIC_API_KEY=sk-ant-xxx...
DEFAULT_LLM_PROVIDER=anthropic
DEFAULT_LLM_MODEL=claude-3-5-sonnet-20241022
```

#### 3. OpenAI
**注册**: https://platform.openai.com/
**模型**: GPT-4, GPT-3.5
**定价**: 按使用付费

```env
OPENAI_API_KEY=sk-xxx...
DEFAULT_LLM_PROVIDER=openai
DEFAULT_LLM_MODEL=gpt-4
```

### 配置优先级 / Configuration Priority

系统将按以下顺序使用提供商:
1. `DEFAULT_LLM_PROVIDER`（如果设置且API密钥存在）
2. NVIDIA（如果API密钥存在）
3. Anthropic（如果API密钥存在）
4. OpenAI（如果API密钥存在）

### 测试配置 / Testing Your Setup

配置API密钥后，测试它们:

```bash
# 使用Docker
docker logs inkspire_backend | grep -i api

# 或直接测试API
curl http://localhost:8000/api/v1/health
```

## 🚀 快速开始 / Quick Start

### 前置要求 / Prerequisites

- Docker 和 Docker Compose
- Python 3.11+ (本地开发)
- Node.js 20+ (本地开发)

### 🐳 Docker部署（推荐） / Docker Deployment (Recommended)

#### 1. 克隆仓库 / Clone Repository
```bash
git clone <repository-url>
cd InkSpire
```

#### 2. 配置环境变量 / Configure Environment Variables
```bash
cp docker/.env.example docker/.env
# 编辑docker/.env，添加你的API密钥
nano docker/.env
```

#### 3. 启动服务 / Start Services
```bash
# 使用便捷脚本（推荐）
./docker-start.sh start

# 或手动启动
cd docker
docker-compose up -d

# 运行数据库迁移
docker exec inkspire_backend alembic upgrade head
```

#### 4. 访问应用 / Access Application
- 前端 / Frontend: http://localhost:3000
- 后端API / Backend API: http://localhost:8000
- API文档 / API Docs: http://localhost:8000/docs

### 💻 本地开发 / Local Development

#### 后端 / Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 创建.env文件
cat > .env << EOF
DATABASE_URL=sqlite+aiosqlite:///./data/inkspire.db
SECRET_KEY=your-secret-key
NVIDIA_API_KEY=your-nvidia-key
CORS_ORIGINS=http://localhost:3000
EOF

# 运行迁移
alembic upgrade head

# 启动服务器
uvicorn app.main:app --reload --port 8000
```

#### 前端 / Frontend
```bash
cd frontend
npm install

# 创建.env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# 启动开发服务器
npm run dev
```

---

## 📖 用户指南 / User Guide

### 创作流程 / Creation Workflow

1. **创建小说 / Create Novel**
   - 输入故事创意 / Input story idea
   - 选择类型（17种可选）/ Choose genre (17 options)
   - 点击创建 / Click create

2. **AI对话（可选）/ AI Dialogue (Optional)**
   - AI生成3-5个问题 / AI generates 3-5 questions
   - 回答问题澄清需求 / Answer questions to clarify
   - 完成对话生成大纲 / Complete to generate outline

3. **生成大纲 / Generate Outline**
   - 点击"生成大纲" / Click "Generate Outline"
   - AI创建章节大纲 / AI creates chapter outline
   - 确认或重新生成 / Confirm or regenerate

4. **生成章节 / Generate Chapters**
   - 选择章节编号 / Select chapter number
   - 点击"生成章节" / Click "Generate Chapter"
   - 实时查看生成过程 / Watch generation in real-time
   - 逐章生成完成 / Generate chapter by chapter

5. **编辑完善 / Edit & Refine**
   - 编辑章节内容 / Edit chapter content
   - 版本自动保存 / Automatic version saving
   - 随时回滚 / Rollback anytime

---

## 📊 API端点 / API Endpoints

### 认证 / Authentication
- `POST /api/v1/auth/register` - 注册 / Register
- `POST /api/v1/auth/login` - 登录 / Login
- `GET /api/v1/auth/me` - 获取当前用户 / Get current user
- `POST /api/v1/auth/forgot-password` - 忘记密码 / Forgot password
- `POST /api/v1/auth/reset-password` - 重置密码 / Reset password

### 小说管理 / Novel Management
- `POST /api/v1/novels` - 创建小说 / Create novel
- `GET /api/v1/novels` - 获取小说列表 / List novels
- `GET /api/v1/novels/{id}` - 获取小说详情 / Get novel details
- `PUT /api/v1/novels/{id}` - 更新小说 / Update novel
- `DELETE /api/v1/novels/{id}` - 删除小说 / Delete novel

### 生成功能 / Generation
- `POST /api/v1/generation/outline` - 生成大纲 / Generate outline
- `POST /api/v1/generation/chapter` - 生成章节 / Generate chapter
- `POST /api/v1/generation/stream` - 流式生成章节 ⭐ / Stream chapter generation
- `GET /api/v1/generation/tasks/{id}` - 查询任务状态 / Get task status

### 章节管理 / Chapter Management
- `GET /api/v1/novels/{id}/chapters` - 获取章节列表 / List chapters
- `GET /api/v1/novels/{id}/chapters/{number}` - 获取章节 / Get chapter
- `PUT /api/v1/novels/{id}/chapters/{number}` - 更新章节 / Update chapter
- `POST /api/v1/novels/{id}/chapters/{number}/regenerate` - 重新生成 / Regenerate

### 对话功能 / Dialogue
- `POST /api/v1/novels/{id}/dialogue/start` - 开始对话 / Start dialogue
- `POST /api/v1/novels/{id}/dialogue/message` - 发送消息 / Send message
- `POST /api/v1/novels/{id}/dialogue/end` - 结束对话 / End dialogue
- `GET /api/v1/novels/{id}/dialogue/summary` - 获取对话摘要 / Get dialogue summary

### 用户设置 / User Settings
- `POST /api/v1/users/llm-config` - 创建LLM配置 / Create LLM config
- `PUT /api/v1/users/llm-config` - 更新LLM配置 / Update LLM config
- `GET /api/v1/users/llm-config` - 获取LLM配置 / Get LLM config
- `DELETE /api/v1/users/llm-config` - 删除LLM配置 / Delete LLM config

---

## 🔧 Docker管理命令 / Docker Management Commands

### 便捷脚本 / Convenience Script
```bash
# 启动所有服务 / Start all services
./docker-start.sh start

# 停止所有服务 / Stop all services
./docker-start.sh stop

# 重启服务 / Restart services
./docker-start.sh restart

# 查看状态 / Check status
./docker-start.sh status

# 查看日志 / View logs
./docker-start.sh logs              # 所有服务 / All services
./docker-start.sh logs backend      # 特定服务 / Specific service

# 运行迁移 / Run migrations
./docker-start.sh migrate
```

### 手动命令 / Manual Commands
```bash
# 启动服务 / Start services
cd docker
docker-compose up -d --build

# 停止服务 / Stop services
docker-compose down -v

# 查看日志 / View logs
docker-compose logs -f

# 运行迁移 / Run migrations
docker exec inkspire_backend alembic upgrade head

# 访问后端shell / Access backend shell
docker exec -it inkspire_backend bash

# 访问数据库 / Access database
docker exec -it inkspire_postgres psql -U inkspire inkspire
```

---

## 📈 性能指标 / Performance Metrics

- API响应时间 / API Response: < 500ms (p95)
- 章节生成时间 / Chapter Generation: < 2分钟 / minutes
- 摘要压缩比 / Summary Compression: 1/20 到 1/100
- 系统正常运行时间 / System Uptime: > 99.5%

---

## 🔒 安全特性 / Security Features

- JWT认证 / JWT Authentication
- bcrypt密码哈希 / bcrypt Password Hashing
- CORS保护 / CORS Protection
- SQL注入防护 / SQL Injection Prevention (SQLAlchemy)
- XSS防护 / XSS Protection (React)
- 密码重置Token / Password Reset Token

---

## 🚧 未来计划 / Future Roadmap

### 短期 / Short-term
- [ ] 批量章节生成 / Batch chapter generation
- [ ] 导出EPUB/PDF / Export to EPUB/PDF
- [ ] 更丰富的编辑器 / Richer editor
- [ ] 章节模板 / Chapter templates

### 中期 / Mid-term
- [ ] 角色关系图谱 / Character relationship graph
- [ ] 情节一致性验证 / Plot consistency validation
- [ ] 多用户协作 / Multi-user collaboration
- [ ] 评论和反馈系统 / Comment and feedback system

### 长期 / Long-term
- [ ] 移动端应用 / Mobile app
- [ ] 语音朗读功能 / Text-to-speech
- [ ] AI辅助编辑 / AI-assisted editing
- [ ] 出版平台集成 / Publishing platform integration

---

## 🧪 测试 / Testing

### 后端测试 / Backend Tests
```bash
cd backend
pytest tests/
```

### 前端测试 / Frontend Tests
```bash
cd frontend
npm test
```

### E2E测试 / E2E Tests
```bash
npm run test:e2e
```

---

## 🤝 贡献指南 / Contributing

欢迎贡献！请遵循以下步骤：

1. Fork项目 / Fork the project
2. 创建特性分支 / Create feature branch (`git checkout -b feature/AmazingFeature`)
3. 提交更改 / Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 / Push to branch (`git push origin feature/AmazingFeature`)
5. 开启Pull Request / Open a Pull Request

---

## 📝 许可证 / License

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details

---

## 📧 联系方式 / Support

- 问题反馈 / Issues: [GitHub Issues](https://github.com/yourusername/InkSpire/issues)
- 邮件 / Email: support@inkspire.example.com
- 文档 / Documentation: [docs/WorkTree.md](docs/WorkTree.md)

---

## 🙏 致谢 / Acknowledgments

- Anthropic - Claude API
- OpenAI - GPT models
- NVIDIA - Free API access
- FastAPI - 现代Web框架
- Next.js - React框架
- shadcn/ui - UI组件库

---

**Built with ❤️ for writers and AI enthusiasts**

**为作家和AI爱好者构建**
