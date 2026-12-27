# NEUROFLOW

**The AI Software Engineer That Proves Its Work.**

NEUROFLOW turns natural-language software requirements into an implementation workflow with explicit requirement traceability, execution evidence, tests, and bounded repair attempts.

## Project status

This repository currently contains the frontend MVP. The backend API and execution services are planned and will be added in subsequent commits. The frontend expects the API contract documented in `src/lib/api.ts` and the setup notes below.

## Frontend

- Next.js 15, React 19, TypeScript
- Tailwind CSS 4
- Dashboard, project creation, requirement review, and project workspace

### Run locally

1. Install Node.js 20.9 or newer.
2. Install dependencies:

   ```bash
   npm install
   ```

3. Copy `.env.local.example` to `.env.local` and set `NEXT_PUBLIC_API_URL` to the backend URL. The default is `http://127.0.0.1:8000`.
4. Start the development server:

   ```bash
   npm run dev
   ```

5. Open http://localhost:3000.

### Current API contract

The frontend is designed to connect to these backend endpoints:

- `GET /health`
- `GET /health/db`
- `GET /health/ai`
- `GET /api/v1/projects`
- `POST /api/v1/projects`
- `POST /api/v1/projects/{id}/requirements/extract`
- `GET /api/v1/projects/{id}/requirements`
- `POST /api/v1/projects/{id}/requirements/approve`

These endpoints are integration targets, not a claim that the backend has already been implemented.

## Product principle

A requirement is not marked verified merely because code was generated. NEUROFLOW should distinguish planned, implemented, executed, tested, and verified states, and attach evidence to verification outcomes.

## Roadmap

1. Backend foundation and persistence.
2. Requirement extraction and approval API.
3. Architecture and task planning pipeline.
4. Code generation and isolated execution.
5. Requirement-linked testing and evidence.
6. Bounded self-repair and final verification report.

## Security direction

Generated code must execute in an isolated, resource-limited environment. Never execute generated code inside the API server process or with privileged Docker access.
