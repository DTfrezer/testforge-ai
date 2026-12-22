# TestForge — AI Test Engineer

TestForge is an AI-assisted automated testing platform built with Python, FastAPI and React. It analyzes public GitHub repositories, retrieves relevant Python code, generates pytest test cases using an LLM, and executes generated tests inside isolated Docker containers.

## Features

- **GitHub integration:** Import public GitHub repositories.
- **Code analysis:** Analyze Python functions and classes using AST.
- **RAG-style retrieval:** Retrieve relevant code context for test generation.
- **AI test generation:** Generate pytest test cases using an OpenAI-compatible LLM.
- **Offline mode:** Use a starter test scaffold when no API key is configured.
- **Isolated execution:** Run generated tests in Docker with network restrictions and resource limits.
- **Test history:** Store projects and previous test runs.
- **REST API:** Manage projects, analyze code and execute test runs.
- **React dashboard:** View projects and test execution results.
- **CI:** Run backend unit tests through GitHub Actions.

## Tech Stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, JavaScript |
| AI | LLM API |
| Code analysis | Python AST |
| Retrieval | AST chunks and lexical ranking |
| Testing | pytest |
| Database | SQLite |
| Execution | Docker |
| CI/CD | GitHub Actions |
| Version control | Git, GitHub |

## Project Structure

```text
TestForge/
├── backend/
│   ├── app/
│   │   ├── ai.py
│   │   ├── analyzer.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── runner.py
│   │   └── schemas.py
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── index.html
│   └── package.json
├── infra/
│   └── Runner.Dockerfile
├── .github/
│   └── workflows/
│       └── ci.yml
├── Dockerfile.backend
├── docker-compose.yml
└── README.md
```

## Requirements

- Python 3.11 or newer
- Node.js 20 or newer
- npm
- Git
- Docker Desktop
- An OpenAI-compatible API key for real AI test generation (optional)

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/testforge-ai.git
cd testforge-ai
```

### 2. Set up the backend

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure the API key in `backend/.env` if you want real LLM-based test generation.

### 3. Start the backend

```powershell
uvicorn app.main:app --reload
```

Backend: http://localhost:8000

API documentation: http://localhost:8000/docs

### 4. Build the isolated test runner

From the main project directory, run:

```powershell
docker build -t testforge-runner -f infra/Runner.Dockerfile .
```

Docker Desktop must be running to execute generated tests.

### 5. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## Docker Compose

From the project root, configure `backend/.env` and run:

```powershell
docker compose up --build
```

Build the test runner image separately using the command above.

**Security warning:** The API container uses the Docker socket to launch test containers. Access to this socket can provide powerful host-level privileges. Use this setup only on your own development machine, not on a publicly accessible server.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/api/projects` | Create or import a project |
| GET | `/api/projects` | List projects |
| GET | `/api/projects/{id}/analysis` | View code analysis |
| POST | `/api/projects/{id}/runs` | Generate and execute tests |
| GET | `/api/projects/{id}/runs` | View test history |
| GET | `/api/runs/{id}` | View an individual run |

## How It Works

1. Import a public GitHub repository.
2. Analyze Python source code and identify functions and classes.
3. Retrieve relevant code context.
4. Send the context to an LLM to generate pytest test cases.
5. Execute the generated tests in an isolated Docker container.
6. Store and display the execution results.

## Current Limitations

- Retrieval currently uses AST chunks and lexical ranking, not a vector database or embedding model.
- The current workflow generates and runs tests; autonomous failure repair and retry are future enhancements.
- Only public HTTPS GitHub repositories are supported.
- GitHub OAuth and private repository support are not included.
- Generated tests should be reviewed by a developer. Passing tests do not guarantee that software is bug-free.

## Future Improvements

- Add semantic search using embeddings and a vector database.
- Integrate GitHub pull request webhooks.
- Build an AI agent that analyzes failures and retries test generation.
- Add code coverage reports using coverage.py.
- Introduce Redis-backed background job processing.
- Add authentication and user-specific projects.
- Support more programming languages.
- Add downloadable test reports.

## Run Backend Tests

```powershell
cd backend
pytest -q
```

## Author

**Sarthak Bhosale**

GitHub: https://github.com/DTfrezer

---

*TestForge — Helping developers generate, execute and manage automated tests with AI.*
