# TestForge — AI Test Engineer

TestForge is a portfolio-grade AI-assisted testing platform. It imports a public GitHub repository, indexes Python functions/classes, retrieves relevant code context, generates pytest tests using an OpenAI-compatible LLM, executes the generated tests in a network-disabled Docker container, and stores run history.

## Features
- FastAPI REST API and React dashboard
- Public GitHub repository import
- Python AST code indexing and lightweight retrieval-augmented context selection
- LLM-based pytest generation (offline scaffold mode if no API key is configured)
- Docker-based test execution with no network, read-only mounts, memory/CPU/PID limits and timeout
- Persistent project and test-run history (SQLite by default)
- Unit tests and Docker Compose development setup

## Requirements
- Python 3.11+ and Git
- Node.js 20+ and npm
- Docker Desktop running (required to execute generated tests)
- An OpenAI-compatible API key for real AI generation (optional for the offline demo scaffold)

## Run locally (recommended)
### 1. Backend
```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```
Edit `backend/.env` and set `OPENAI_API_KEY` to enable LLM test generation. Leave it blank to use the clearly labelled offline starter scaffold.

### 2. Build isolated test runner (from project root, second terminal)
```powershell
docker build -t testforge-runner -f infra/Runner.Dockerfile .
```

### 3. Frontend (third terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. API docs: http://localhost:8000/docs.

## Docker Compose
Create `backend/.env` from `backend/.env.example`, then run from project root:
```powershell
docker compose up --build
```
Build the runner image separately as shown above. The API container needs access to the Docker socket to launch the runner. **Mounting the Docker socket gives the API container powerful host-level capabilities; use this only on your own development machine, never on a public server.**

## API overview
- `GET /health` — health check
- `POST /api/projects` — create/import a project: `{ "name": "Demo", "repo_url": "https://github.com/owner/repo" }`
- `GET /api/projects` — list projects
- `GET /api/projects/{id}/analysis` — inspect indexed Python symbols
- `POST /api/projects/{id}/runs` — generate and execute tests
- `GET /api/projects/{id}/runs` — run history
- `GET /api/runs/{id}` — one run

## Important security notes
Generated code is untrusted. Test execution is designed for Docker with network disabled, resource limits and read-only mounts. Do not replace this with direct host execution. Docker isolation is not a perfect security boundary; for production, use disposable hardened workers/VMs, strict image and repository allowlists, authentication, rate limits, audit logs, secret isolation and a queue. Do not expose the Docker socket-backed API publicly.

## Current scope and honest limitations
- The initial RAG implementation uses AST chunks and lexical ranking, not a vector database or embedding model yet.
- The first agent workflow is a single generate-then-run pipeline; autonomous failure repair/retry and pull-request webhooks are planned extensions, not claimed as implemented.
- Repository import supports public HTTPS GitHub URLs only. Private repositories and OAuth are not included.
- Generated tests need human review; a passing generated test is not proof of correctness.

## Run backend unit tests
```powershell
cd backend
pytest -q
```

## Suggested next engineering milestones
1. Add authentication and per-user project ownership.
2. Add GitHub App/OAuth and pull-request diff ingestion.
3. Add embeddings + a vector store for semantic RAG.
4. Add a bounded agent loop: inspect failure, revise test, rerun (max 2 attempts).
5. Add coverage.py, structured test results and downloadable reports.
6. Move runs to a Redis-backed job queue and isolated worker service.
