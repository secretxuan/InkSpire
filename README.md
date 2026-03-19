# InkSpire - AI Novel Generation Platform

A revolutionary platform for creating unlimited-length novels using AI, powered by an innovative chapter summary mechanism that breaks through LLM context limitations.

## 🔑 API Key Configuration

**Important**: You must configure at least one LLM API provider to use AI features.

### Supported Providers

#### 1. NVIDIA (Recommended - Free Tier Available)
**Signup**: https://build.nvidia.com/
**Models**: Qwen, Llama, Mistral, and more
**Free Tier**: Yes, with rate limits

```env
NVIDIA_API_KEY=nvapi-xxx...
DEFAULT_LLM_PROVIDER=nvidia
DEFAULT_LLM_MODEL=qwen/qwen3.5-122b-a10b
```

#### 2. Anthropic Claude
**Signup**: https://console.anthropic.com/
**Models**: Claude 3.5 Sonnet, Claude 3 Opus
**Pricing**: Pay-per-use

```env
ANTHROPIC_API_KEY=sk-ant-xxx...
DEFAULT_LLM_PROVIDER=anthropic
DEFAULT_LLM_MODEL=claude-3-5-sonnet-20241022
```

#### 3. OpenAI
**Signup**: https://platform.openai.com/
**Models**: GPT-4, GPT-3.5
**Pricing**: Pay-per-use

```env
OPENAI_API_KEY=sk-xxx...
DEFAULT_LLM_PROVIDER=openai
DEFAULT_LLM_MODEL=gpt-4
```

### Configuration Priority

The system will use providers in this order:
1. `DEFAULT_LLM_PROVIDER` (if set and API key exists)
2. NVIDIA (if API key exists)
3. Anthropic (if API key exists)
4. OpenAI (if API key exists)

### Testing Your Setup

After configuring API keys, test them:

```bash
# With Docker
docker logs inkspire_backend | grep -i api

# Or test the API directly
curl http://localhost:8000/api/v1/health
```

## 🚀 The Core Innovation

**Problem**: Long novels (1M+ words) cannot fit entirely into LLM context windows.

**Solution**: Chapter Summary Mechanism
- Generate compressed summaries alongside each chapter (1/20 to 1/100 of original length)
- Build context for new chapters using: all previous summaries + previous full chapter
- Enables unlimited novel length while maintaining narrative consistency

## 🏗️ Architecture

### Tech Stack

**Backend:**
- Python 3.11 + FastAPI
- PostgreSQL (with asyncpg)
- Redis (caching)
- SQLAlchemy 2.0 + Alembic
- Multi-LLM support (Claude, OpenAI)

**Frontend:**
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS + shadcn/ui
- Zustand (state management)
- SSE streaming for real-time generation

**Infrastructure:**
- Docker + Docker Compose
- PostgreSQL 15
- Redis 7

## 📁 Project Structure

```
InkSpire/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API endpoints
│   │   ├── core/            # Core business logic
│   │   │   ├── context_manager.py    # CHAPTER SUMMARY MECHANISM (CORE)
│   │   │   ├── novel_generator.py    # Generation orchestration
│   │   │   ├── prompt_engine.py      # Genre-specific prompts
│   │   │   ├── dialogue_manager.py   # Multi-turn dialogue
│   │   │   └── editor_service.py     # Version control
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/llm/    # LLM abstraction layer
│   │   ├── db/              # Database configuration
│   │   └── utils/           # Utilities
│   ├── alembic/             # Database migrations
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/(pages)/     # Next.js pages
│   │   ├── components/      # React components
│   │   ├── lib/             # Utilities & API client
│   │   │   ├── streaming.ts # SSE handling
│   │   │   └── store.ts     # Zustand stores
│   │   └── types/           # TypeScript types
│   └── package.json
├── docker/
│   └── docker-compose.yml
└── README.md
```

## 🚦 Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 20+ (for local development)

### 📝 Environment Configuration

InkSpire uses different environment files for different deployment modes:

#### Docker Deployment (Recommended)
**File**: `docker/.env` - **This is the main configuration file for Docker**

This file is used when running the application with Docker Compose and includes:
- PostgreSQL database configuration
- Redis cache configuration
- LLM API keys (Anthropic, OpenAI, NVIDIA)
- Security settings (JWT, CORS)
- Frontend API URL

**Setup**:
```bash
cp docker/.env.example docker/.env
# Edit docker/.env and add your API keys
```

**Required Variables**:
```env
# LLM API Keys (at least one is required)
ANTHROPIC_API_KEY=your-anthropic-api-key
OPENAI_API_KEY=your-openai-api-key
NVIDIA_API_KEY=your-nvidia-api-key

# Default LLM provider
DEFAULT_LLM_PROVIDER=nvidia  # or anthropic/openai
DEFAULT_LLM_MODEL=qwen/qwen3.5-122b-a10b
```

#### Local Development
**Files**: `.env` (root) and `backend/.env`

These files are used for local development without Docker:
- Uses SQLite database (no PostgreSQL required)
- Uses localhost URLs
- Simpler setup for development

**Setup**:
```bash
# Copy .env.example to .env in the root directory
cp .env.example .env

# Copy backend/.env.example to backend/.env (if exists)
# Edit both files with your API keys
```

### 🐳 Quick Start with Docker (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd InkSpire
```

2. **Configure environment variables**
```bash
cp docker/.env.example docker/.env
# Edit docker/.env with your API keys
nano docker/.env  # or use your preferred editor
```

3. **Start all services**
```bash
# Use the convenience script (recommended)
./docker-start.sh start

# Or manually
cd docker
docker-compose up -d

# Run migrations (if not using the script)
docker exec inkspire_backend alembic upgrade head
```

### 🛠️ Docker Management Commands

The project includes a convenience script `docker-start.sh` for managing Docker services:

```bash
# Start all services
./docker-start.sh start

# Stop all services
./docker-start.sh stop

# Restart services
./docker-start.sh restart

# Check status
./docker-start.sh status

# View logs
./docker-start.sh logs              # All services
./docker-start.sh logs backend      # Specific service

# Run migrations
./docker-start.sh migrate
```

**Manual Docker commands** (if you prefer):
```bash
# Start services
cd docker
docker-compose up -d --build

# Stop services
docker-compose down -v

# View logs
docker-compose logs -f

# Run migrations
docker exec inkspire_backend alembic upgrade head

# Access backend shell
docker exec -it inkspire_backend bash

# Access database
docker exec -it inkspire_postgres psql -U inkspire inkspire
```

5. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 🔧 Environment Files Explained

InkSpire has multiple `.env` files for different purposes. Here's what each one does:

### ✅ Essential Files

#### 1. `docker/.env` (Docker Deployment - Main)
**Purpose**: Main configuration for Docker deployment
**Used by**: Docker Compose
**Database**: PostgreSQL
**Cache**: Redis
**When to use**: When running the full application with Docker

**Key features**:
- Production-ready database setup
- Redis caching enabled
- Service networking (postgres, redis instead of localhost)
- Complete LLM provider support

#### 2. `.env` (Root Directory - Local Development)
**Purpose**: Local development without Docker
**Used by**: Backend when running locally
**Database**: SQLite
**When to use**: For quick local development and testing

**Key features**:
- Simple setup (no external services)
- SQLite database (no PostgreSQL required)
- Uses localhost URLs
- Faster iteration for development

### 📁 Supporting Files

#### 3. `backend/.env` (Backend-Specific Local Development)
**Purpose**: Backend-specific local configuration
**Used by**: Backend when running locally from backend directory
**When to use**: When working exclusively on backend

#### 4. `docker/.env.example` (Template)
**Purpose**: Template for Docker environment variables
**Used by**: Copy to create `docker/.env`
**When to use**: When setting up Docker for the first time

#### 5. `docker/.env.backup` (Backup)
**Purpose**: Backup of previous Docker configuration
**When to use**: Only for recovery, not used in normal operation

### 🎯 Which File Should You Use?

| Scenario | File to Use | Database | Services |
|----------|-------------|----------|----------|
| **Production/Full Stack** | `docker/.env` | PostgreSQL | Full Docker |
| **Quick Backend Testing** | `.env` or `backend/.env` | SQLite | Backend only |
| **Frontend Development** | None needed | N/A | Frontend only |

### ⚙️ Environment Variables Reference

**Required Variables** (for full functionality):
```env
# LLM API Keys (at least one required)
ANTHROPIC_API_KEY=sk-ant-xxx...
OPENAI_API_KEY=sk-xxx...
NVIDIA_API_KEY=nvapi-xxx...

# Default LLM Provider
DEFAULT_LLM_PROVIDER=nvidia  # Options: anthropic, openai, nvidia
DEFAULT_LLM_MODEL=qwen/qwen3.5-122b-a10b
```

**Optional Variables** (have sensible defaults):
```env
# Database (auto-configured based on deployment mode)
DATABASE_URL=...  # Auto-set by Docker or local setup

# Security
SECRET_KEY=...  # Auto-generated in development
JWT_ALGORITHM=HS256  # Default value

# CORS
CORS_ORIGINS=http://localhost:3000  # Default value
```

### 🚨 Common Mistakes to Avoid

1. **Using `localhost` in Docker**: When using Docker, database URLs should use service names (`postgres:5432`, not `localhost:5432`)
2. **Missing API Keys**: At least one LLM API key is required for AI features to work
3. **Wrong File**: Editing `.env` when using Docker will have no effect (edit `docker/.env` instead)
4. **Whitespace Issues**: Avoid quotes around environment variable values
5. **Committing Secrets**: Never commit `.env` files with real API keys to version control

### 💻 Local Development Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file in backend directory
cat > .env << EOF
DATABASE_URL=sqlite+aiosqlite:///./data/inkspire.db
SECRET_KEY=your-secret-key
ANTHROPIC_API_KEY=your-key
OPENAI_API_KEY=your-key
NVIDIA_API_KEY=your-key
CORS_ORIGINS=http://localhost:3000
EOF

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install

# Create .env.local file
cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
EOF

# Start dev server
npm run dev
```

### Local Development Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up database
export DATABASE_URL="postgresql+asyncpg://inkspire:inkspire_password@localhost:5432/inkspire"
export REDIS_URL="redis://localhost:6379/0"
export ANTHROPIC_API_KEY="your-key"
export OPENAI_API_KEY="your-key"

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install

# Configure API URL
export NEXT_PUBLIC_API_URL="http://localhost:8000"

# Start dev server
npm run dev
```

## 🔑 Key Features

### 1. Chapter Summary Mechanism (Core Innovation)
- Automatic chapter summarization (1/20 to 1/100 compression)
- Preserves: foreshadowing, suspense, character changes, plot points
- Redis caching for performance
- Enables unlimited novel generation

### 2. Multi-Turn Dialogue
- AI asks clarifying questions before outline generation
- Helps refine user's vision
- Improves outline quality

### 3. Genre-Specific Generation
- 11 genres supported (Fantasy, Sci-Fi, Mystery, Romance, etc.)
- Custom prompts for each genre
- Optimized writing style and conventions

### 4. Real-Time Streaming
- Server-Sent Events (SSE) for live generation
- Word-by-word output display
- Enhanced user experience

### 5. Version Control
- Track all chapter edits
- Rollback to previous versions
- Edit history comparison

## 📊 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and receive JWT
- `GET /api/v1/auth/me` - Get current user info

### Novels
- `POST /api/v1/novels` - Create new novel
- `GET /api/v1/novels` - List user's novels
- `GET /api/v1/novels/{id}` - Get novel details
- `PUT /api/v1/novels/{id}` - Update novel
- `DELETE /api/v1/novels/{id}` - Delete novel

### Generation
- `POST /api/v1/generation/outline` - Generate outline
- `POST /api/v1/generation/chapter` - Generate chapter (non-streaming)
- `POST /api/v1/generation/stream` - Stream chapter generation (SSE)
- `GET /api/v1/generation/tasks/{id}` - Get task status

### Chapters
- `GET /api/v1/novels/{id}/chapters` - List chapters
- `GET /api/v1/novels/{id}/chapters/{number}` - Get chapter
- `PUT /api/v1/novels/{id}/chapters/{number}` - Update chapter
- `POST /api/v1/novels/{id}/chapters/{number}/regenerate` - Regenerate chapter

### Dialogue
- `POST /api/v1/novels/{id}/dialogue/start` - Start clarification dialogue
- `POST /api/v1/novels/{id}/dialogue/message` - Send message in dialogue
- `POST /api/v1/novels/{id}/dialogue/end` - End dialogue

## 🎯 User Journey

1. **Idea Input**: User provides story idea and genre
2. **Dialogue (Optional)**: AI asks clarifying questions
3. **Outline Generation**: AI creates detailed chapter-by-chapter outline
4. **Chapter Generation**: Generate chapters one-by-one with streaming
5. **Manual Editing**: Edit and refine chapters with version control
6. **Publish**: Share completed novels

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📈 Performance Metrics

- API response time: < 500ms (p95)
- Chapter generation time: < 2 minutes
- Summary compression: 1/20 to 1/100 of original
- System uptime: > 99.5%

## 🔒 Security

- JWT authentication
- Password hashing with bcrypt
- CORS protection
- SQL injection prevention (SQLAlchemy)
- XSS protection (React)

## 🚧 Future Enhancements

- [ ] Multi-language support
- [ ] Character relationship tracking
- [ ] Plot consistency validation
- [ ] Export to EPUB/PDF
- [ ] Collaboration features
- [ ] Publication platform integration

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting PRs.

## 📧 Support

For issues and questions, please open a GitHub issue or contact support@inkspire.example.com.

---

**Built with ❤️ for writers and AI enthusiasts**
