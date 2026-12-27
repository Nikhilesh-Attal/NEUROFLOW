# NEUROFLOW Backend

FastAPI backend for the NEUROFLOW requirement-driven software engineering workflow.

## Current capabilities

- Project creation and listing.
- Local Ollama-based requirement extraction.
- Requirement review and approval.
- Architecture planning from approved requirements.
- Structured component, data-model, API, file-structure, and implementation-task output.
- Validation that generated file/task mappings use known requirement IDs.
- SQLite by default; PostgreSQL can be configured with `DATABASE_URL`.

## Run locally

From the `backend` directory:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Architecture planning flow

1. Create a project.
2. Extract requirements with `POST /api/v1/projects/{project_id}/requirements/extract`.
3. Review the draft requirements and approve them with `POST /api/v1/projects/{project_id}/requirements/approve`.
4. Generate a plan with `POST /api/v1/projects/{project_id}/planning/generate`.
5. Retrieve the saved plan with `GET /api/v1/projects/{project_id}/planning`.

The planning endpoint requires every stored requirement to be approved. The generated plan is validated before it is saved. Requirement IDs referenced by files and tasks must exist in the project's approved requirements.

## Ollama configuration

Set `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, and `OLLAMA_TIMEOUT_SECONDS` in `.env`. The default model is `qwen2.5-coder:7b`. If the API runs inside Docker while Ollama runs on the host, use `http://host.docker.internal:11434`.

## Tests

Run from `backend`:

```bash
pytest -q
```

## Not implemented yet

Code generation, isolated execution, test orchestration, evidence capture, bounded self-repair, authentication, and database migrations remain future modules. Database table creation currently uses SQLAlchemy metadata during application startup; production migration management is not yet configured.
