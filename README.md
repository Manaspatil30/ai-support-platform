# AI Support Platform Monorepo

This repository now contains a production-style full-stack AI customer support platform built alongside the original mortgage calculator files.

## Project structure

```text
backend/   FastAPI, SQLAlchemy, Alembic, Celery, OpenAI, Qdrant integration
frontend/  Next.js App Router, TypeScript, Tailwind, shadcn-style UI components
docker-compose.yml
```

## Phase 1: Backend scaffolding, database, auth

Built:

- FastAPI app with modular structure under `app/api`, `app/core`, `app/models`, `app/schemas`, `app/services`, `app/workers`
- SQLAlchemy 2.0 async models for users, organizations, documents, chunks, conversations, messages, feedback, tickets, audit logs
- JWT authentication with role-aware access control
- Alembic configuration and initial migration

Run:

```bash
cd backend
cp .env.example .env
pip install .
alembic upgrade head
uvicorn app.main:app --reload
```

## Phase 2: Document upload and ingestion pipeline

Built:

- Upload endpoint for PDF, DOCX, TXT, Markdown, and HTML
- Local file storage service
- Text extraction, chunking with overlap, metadata generation
- Celery ingestion worker
- Embedding abstraction and Qdrant vector upserts

Run:

```bash
cd backend
celery -A app.workers.celery_app.celery_app worker --loglevel=info
```

## Phase 3: Retrieval and AI chat

Built:

- Retrieval service over Qdrant
- OpenAI Responses API integration for grounded answer generation
- Citation mapping from retrieved chunks
- Conversation and message persistence
- Confidence heuristic for low-confidence handling

Run:

```bash
curl -X POST http://localhost:8000/api/v1/chat/query \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"question":"How do I download invoices?"}'
```

## Phase 4: Ticket escalation workflow

Built:

- Automatic escalation when confidence is very low
- Clarifying-question prompt when retrieval is weak
- Ticket create, list, and update APIs
- Analytics overview and audit logging hooks

Run:

```bash
cd backend
python scripts/seed.py
```

## Phase 5: Frontend pages and dashboard

Built:

- Next.js App Router app with responsive dashboard shell
- Login and registration pages
- Chat page with citations panel
- Admin pages for documents, conversations, tickets, and analytics
- Shared UI primitives in a shadcn-style component layout

Run:

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

## Phase 6: Tests, Docker, CI, polish

Built:

- Pytest coverage for auth, upload, retrieval heuristic, and chat flow
- Dockerfiles for backend, worker, and frontend
- Docker Compose stack with PostgreSQL, Redis, and Qdrant
- GitHub Actions CI for backend checks and frontend build
- Example environment files and seed data

Run everything locally:

```bash
docker compose up --build
```

In another terminal:

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python scripts/seed.py
```

## Key backend endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/documents/upload`
- `GET /api/v1/documents`
- `POST /api/v1/documents/{id}/reindex`
- `DELETE /api/v1/documents/{id}`
- `POST /api/v1/chat/query`
- `GET /api/v1/conversations`
- `GET /api/v1/conversations/{id}`
- `POST /api/v1/feedback`
- `POST /api/v1/tickets`
- `GET /api/v1/tickets`
- `PATCH /api/v1/tickets/{id}`
- `GET /api/v1/analytics/overview`

## Notes

- The embedding provider and LLM provider are intentionally isolated behind service classes so they can be swapped later.
- Reranking is currently structured as a hook inside retrieval flow; you can plug in a dedicated reranker or LangGraph orchestration next.
- Streaming UI can be added by extending the chat endpoint to SSE or chunked transfer once you want token-by-token rendering.
