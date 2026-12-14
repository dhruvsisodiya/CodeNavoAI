# CodeNavoAI Setup Guide

## Getting Started

### Prerequisites

- Python 3.11
- Node.js 24
- Git
- Gemini or Groq API key for AI-powered features

### 1. Clone the repository

```bash
git clone https://github.com/dhruvsisodiya/CodeNavoAI.git
cd CodeNavoAI
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key

GEMINI_MODEL=gemini-3.5-flash-lite
GROQ_MODEL=openai/gpt-oss-120b
```

Configure at least one supported LLM provider.
Model availability and API quotas depend on the provider.

Never commit real API keys to GitHub.

### 5. Start the MCP server

From the project root:

```bash
python -m backend.app.mcp_server
```

### 6. Start the FastAPI backend

Open another terminal, activate the virtual environment,
and run from the project root:

```bash
python -m uvicorn backend.app.main:app --reload --port 8001
```

### 7. Start the frontend

Open another terminal:

```bash
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

### Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://127.0.0.1:8001 |
| API documentation | http://127.0.0.1:8001/docs |
| MCP endpoint | http://127.0.0.1:8000/mcp |

The embedding model may download during first-time use.

## Running Tests

From the project root:

```bash
python -m pytest backend/tests -q
python -m ruff check backend --no-cache
python -m bandit -r backend/app -ll
```

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

## Running the Retrieval Benchmark

From the project root:

```bash
python -m benchmarks.retrieval_benchmark
```

The benchmark requires internet access to clone the target
repository and download the embedding model if not cached.


