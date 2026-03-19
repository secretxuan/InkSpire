# InkSpire AI Novel Generation Platform

## Project Overview

This is a greenfield AI-powered novel generation platform that solves the long-context problem in LLMs through an innovative chapter summary mechanism.

## Core Innovation: Chapter Summary Mechanism

**Problem**: LLMs have limited context windows, making it impossible to generate very long novels (1M+ words) while maintaining consistency.

**Solution**:
1. Generate a compressed summary alongside each chapter (1/20 to 1/100 of original length)
2. Build context for chapter N using: outline + all previous summaries + chapter N-1 (full)
3. This creates a cumulative context that grows slowly, enabling unlimited length

**Key Implementation**: `backend/app/core/context_manager.py`

## Architecture

### Backend (Python/FastAPI)
- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL with SQLAlchemy 2.0 (async)
- **Cache**: Redis for summary caching
- **LLM**: Multi-model support (Claude, OpenAI) via Factory pattern
- **Authentication**: JWT with bcrypt password hashing

### Frontend (Next.js 14)
- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS + shadcn/ui components
- **State**: Zustand for global state
- **Real-time**: SSE streaming for chapter generation
- **TypeScript**: Fully typed

### Infrastructure
- **Orchestration**: Docker Compose
- **Services**: PostgreSQL, Redis, Backend API, Frontend

## Key Files

### Critical Implementation Files (in priority order)

1. **`backend/app/core/context_manager.py`** - THE CORE INNOVATION
   - `build_context_for_chapter()` - Assemble context with summaries
   - `generate_summary()` - Create compressed chapter summaries
   - `save_summary()` - Persist to DB and cache to Redis

2. **`backend/app/services/llm/`** - LLM Abstraction
   - `base.py` - Abstract base class
   - `claude.py` - Claude implementation
   - `openai.py` - OpenAI implementation
   - `factory.py` - Factory pattern for multi-model support

3. **`backend/app/core/novel_generator.py`** - Generation Orchestration
   - `generate_outline()` - Create novel outline
   - `generate_chapter()` - Generate with context
   - `generate_chapter_stream()` - Streaming version

4. **`backend/app/api/v1/generation.py`** - Generation API
   - SSE streaming endpoint
   - Task management

5. **`frontend/src/lib/streaming.ts`** - Frontend SSE
   - Real-time text display
   - Error handling

## Database Schema

### Models (in `backend/app/models/`)
- **User** - Authentication and user management
- **Novel** - Novel metadata and status
- **Outline** - Novel outline (chapter-by-chapter breakdown)
- **Chapter** - Chapter content with **summary** field (KEY!)
- **GenerationTask** - Track generation jobs
- **Publication** - Published novels
- **Comment** - User comments

### Key Field: `Chapter.summary`
This TEXT field stores the compressed summary (1/20 to 1/100 of content) that enables the context mechanism.

## User Journey

1. **Idea Input** (`/novels/create`) - User provides story idea + genre
2. **Dialogue** (Optional) - AI asks 3-5 clarifying questions
3. **Outline Generation** - Creates detailed chapter outline
4. **Chapter Generation** - Generate chapters with streaming display
5. **Manual Editing** - Edit chapters with version control
6. **Publish** - Share with community

## API Endpoints

### Authentication
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

### Novels
- `POST /api/v1/novels`
- `GET /api/v1/novels`
- `GET /api/v1/novels/{id}`
- `PUT /api/v1/novels/{id}`

### Generation
- `POST /api/v1/generation/outline`
- `POST /api/v1/generation/chapter`
- `POST /api/v1/generation/stream` - **SSE streaming**

### Chapters
- `GET /api/v1/novels/{id}/chapters`
- `PUT /api/v1/novels/{id}/chapters/{number}`
- `POST /api/v1/novels/{id}/chapters/{number}/regenerate`

## Development Commands

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Docker
```bash
cd docker
docker-compose up -d
```

## Environment Variables

Required in `docker/.env`:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT signing key
- `ANTHROPIC_API_KEY` - Claude API key
- `OPENAI_API_KEY` - OpenAI API key
- `CORS_ORIGINS` - Frontend URL
- `NEXT_PUBLIC_API_URL` - Backend API URL

## Testing Strategy

1. **Unit Tests** - Test core business logic (context_manager, novel_generator)
2. **Integration Tests** - Test API endpoints
3. **E2E Tests** - Test complete user journeys

## Performance Targets

- API response: < 500ms (p95)
- Chapter generation: < 2 minutes
- Summary compression: 1/20 to 1/100
- Uptime: > 99.5%

## Code Conventions

- **Python**: Follow PEP 8, use type hints
- **TypeScript**: Strict mode enabled
- **Async/Await**: Use throughout backend
- **Error Handling**: Never swallow errors, always propagate
- **Comments**: Explain WHY, not WHAT

## Common Tasks

### Adding a new LLM provider
1. Create class in `backend/app/services/llm/{provider}.py`
2. Implement BaseLLM interface
3. Add to LLMFactory

### Adding a new genre
1. Add to Genre enum
2. Add genre-specific prompt in PromptEngine
3. Update frontend genre selector

### Modifying summary compression
1. Edit `generate_summary()` in context_manager.py
2. Adjust target length calculation
3. Update validation logic

## Troubleshooting

### Database issues
```bash
# Reset database
alembic downgrade base
alembic upgrade head
```

### Redis connection issues
```bash
# Check Redis is running
docker-compose ps redis
docker-compose logs redis
```

### LLM API errors
- Check API keys in environment
- Verify rate limits
- Check API status pages

## Notes

- This is a complete greenfield implementation
- All code is original (no external templates)
- The chapter summary mechanism is the key differentiator
- SSE streaming is critical for UX during generation
- Redis caching significantly improves performance
