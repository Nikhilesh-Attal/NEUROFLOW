# NEUROFLOW Backend

FastAPI backend foundation for the NEUROFLOW MVP.

## Requirements
- Python 3.11+
- Ollama running locally for AI requirement extraction

## Setup (Windows PowerShell)

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs.

## Environment
- `DATABASE_URL`: defaults to a local SQLite database at `backend/neuroflow.db`. For Supabase, set a PostgreSQL SQLAlchemy URL (for example, `postgresql+psycopg://...`).
- `OLLAMA_BASE_URL`: defaults to `http://127.0.0.1:11434`.
- `OLLAMA_MODEL`: defaults to `qwen2.5-coder:7b`. Pull the model separately with Ollama before using extraction.
- `CORS_ORIGINS`: comma-separated frontend origins, default `http://localhost:3000,http://127.0.0.1:3000`.

## API implemented
- `GET /health`
- `GET /health/db`
- `GET /health/ai`
- `GET /api/v1/projects`
- `POST /api/v1/projects`
- `POST /api/v1/projects/{id}/requirements/extract`
- `GET /api/v1/projects/{id}/requirements`
- `POST /api/v1/projects/{id}/requirements/approve`

Requirement extraction calls the local Ollama API. If Ollama is unavailable or returns invalid output, the API reports an error rather than inventing an AI result.

## Current limitations
This is the backend foundation and requirement-intake stage. Architecture planning, code generation, Docker execution, testing, repair orchestration, authentication, and production-grade migrations are not implemented yet. SQLite is the default for local development; use Supabase PostgreSQL by configuring `DATABASE_URL`.
