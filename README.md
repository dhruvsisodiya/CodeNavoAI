# CodeNavoAI

### Navigate. Understand. Improve.

An agentic codebase intelligence platform that helps developers understand, search, analyze, and improve GitHub repositories using AI.

![CI](https://github.com/dhruvsisodiya/CodeNavoAI/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-19-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Tests](https://img.shields.io/badge/Tests-93-brightgreen)
![MCP](https://img.shields.io/badge/Protocol-MCP-purple)
![LangGraph](https://img.shields.io/badge/Agent-LangGraph-orange)
![Version](https://img.shields.io/badge/Version-0.5.0-blue)

## Overview

Understanding an unfamiliar codebase can be time-consuming,
especially when it contains multiple programming languages,
dependencies, and complex architectural relationships.

CodeNavoAI addresses this problem by combining retrieval-augmented
generation, semantic code search, static analysis, dependency
visualization, and agentic AI within a unified developer workspace.

Developers can provide a public GitHub repository URL and interact
with its codebase through natural language queries.

## Key Features

| Workspace | Functionality |
|---|---|
| Dashboard | Repository indexing and project overview |
| AI Chat | Context-aware code explanations with source references |
| Code Search | Hybrid semantic and keyword-based retrieval |
| Security | Static security and code quality analysis |
| AI Fixes | AI-generated recommendations for detected issues |
| Architecture | Interactive dependency graph and circular dependency detection |
| Test Generator | AI-generated unit test suggestions |
| AI Agent | Multi-step task planning and tool execution |

## System Architecture

```mermaid
flowchart TD
    U[Developer] --> F[React Frontend]
    F --> API[FastAPI Backend]

    API --> RL[Rate Limiter]
    RL --> AG[LangGraph Agent]
    RL --> MCP[MCP Client]
    AG --> MCP

    MCP --> MS[MCP Tool Server]

    MS --> RI[Repository Ingestion]
    MS --> RAG[RAG Engine]
    MS --> SA[Static Analysis]
    MS --> AR[Architecture Analysis]
    MS --> TG[Test Generator]

    RI --> GH[GitHub Repository]
    RI --> CP[Code Parsing and Chunking]
    CP --> SR[Secret Redaction]
    SR --> EM[Sentence Transformer]
    SR --> BM[BM25 Index]
    EM --> VS[FAISS Vector Store]

    VS --> HS[Hybrid Retrieval]
    BM --> HS
    HS --> RAG

    RAG --> LLM[Gemini / Groq]
    TG --> LLM
    SA --> BA[Bandit]
    SA --> RU[Ruff]
    AR --> NX[NetworkX]
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Axios, React Flow |
| Backend | Python, FastAPI, Pydantic |
| Agent orchestration | LangGraph |
| Tool communication | Model Context Protocol |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Vector search | FAISS |
| Keyword retrieval | BM25 |
| Code parsing | Python AST, Tree-sitter |
| LLM providers | Google Gemini, Groq |
| Static analysis | Bandit, Ruff |
| Dependency analysis | NetworkX |
| API protection | SlowAPI |
| Testing | Pytest, FastAPI TestClient |
| Continuous integration | GitHub Actions |

## Repository Processing Pipeline

1. Validate the GitHub repository URL.
2. Clone the repository into a temporary directory.
3. Exclude unsupported, oversized, and sensitive files.
4. Extract structural code elements using AST and Tree-sitter.
5. Generate overlapping text chunks.
6. Apply pattern-based credential redaction.
7. Generate vector embeddings.
8. Build FAISS and BM25 indexes.
9. Retrieve relevant code using weighted hybrid search.
10. Generate grounded responses with source references.

## Hybrid Retrieval

CodeNavoAI combines semantic similarity with keyword matching.

- Semantic search captures contextual relationships.
- BM25 identifies relevant identifiers and exact terminology.
- Weighted Reciprocal Rank Fusion combines both rankings.
- Identifier-aware tokenization handles snake_case and camelCase.

The optimized retrieval configuration uses:

| Parameter | Value |
|---|---|
| Semantic weight | 0.75 |
| Keyword weight | 0.25 |
| Embedding dimensions | 384 |
| Text chunk size | 50 lines |
| Chunk overlap | 10 lines |
| Reciprocal Rank Fusion constant | 60 |

## Retrieval Benchmark

The retrieval pipeline was evaluated using the Career Forge AI
repository, containing 88 indexed files and 1,096 code chunks.

The benchmark consisted of 20 repository-specific questions
with expected source files.

| Method | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| Semantic search | 20% | 55% | 65% | 0.3750 |
| Baseline keyword search | 5% | 10% | 10% | 0.0667 |
| Optimized keyword search | 20% | 20% | 35% | 0.2350 |
| Baseline hybrid search | 20% | 30% | 50% | 0.2975 |
| Optimized hybrid search | 30% | 60% | 70% | 0.4500 |

### Optimization Results

| Metric | Baseline Hybrid | Optimized Hybrid |
|---|---:|---:|
| Hit@5 | 50% | 70% |
| Mean Reciprocal Rank | 0.2975 | 0.4500 |
| Average retrieval latency | 21.14 ms | 20.30 ms |

The optimized hybrid retrieval achieved:

- 20 percentage-point improvement in Hit@5.
- 40% relative improvement in Hit@5.
- 51.3% relative improvement in MRR.

These are preliminary file-level retrieval results from a small
benchmark. The same questions were used during optimization,
and the results do not measure generated-answer accuracy or
generalization to unseen repositories.

Benchmark scripts and CSV results are available in `benchmarks/`.

## Frontend Performance

Lazy loading and code splitting were introduced to reduce the
initial JavaScript bundle.

| Metric | Before | After |
|---|---:|---:|
| Main JavaScript bundle | 794.69 KB | 292.97 KB |
| Gzipped main bundle | 256.82 KB | 95.85 KB |
| Local production build time | 3.44 s | 2.04 s |

The main JavaScript bundle was reduced by approximately 63.1%.

These measurements describe bundle size and local build time,
not total application size or measured browser loading speed.

## Agentic AI

The LangGraph-based agent supports multi-step task execution.

```mermaid
flowchart LR
    Q[User Question] --> P[Task Planner]
    P --> C[Repository Check]
    C --> T[Execute MCP Tool]
    T --> D{More Tasks?}
    D -->|Yes| T
    D -->|No| R[Combined Response]
```

The agent selects tools according to the user's request,
executes planned steps, and returns results with execution status.

## MCP Tools

| Tool | Purpose |
|---|---|
| index_repository | Clone and index a repository |
| repository_info | Retrieve indexed repository information |
| search_code | Search relevant code |
| explain_code | Generate contextual code explanations |
| analyze_repository | Detect potential code issues |
| suggest_fixes | Recommend improvements |
| analyze_architecture | Build dependency graphs |
| generate_tests | Generate illustrative unit tests |

## Security

CodeNavoAI includes several defensive measures:

- GitHub URL validation.
- Sensitive file exclusion.
- Pattern-based credential redaction.
- Symbolic link exclusion.
- Absolute Git executable resolution.
- Restricted Git clone configuration.
- Repository processing limits.
- Subprocess execution timeouts.
- Endpoint-specific API rate limiting.
- Sanitization of credential-related findings.
- Restricted local CORS configuration.
- No automatic execution of generated tests or repository code.

### Resource Limits

| Resource | Limit |
|---|---:|
| Indexed files | 5,000 |
| Individual file size | 1 MB |
| Total indexed source size | 20 MB |
| Indexed chunks | 20,000 |
| Git clone timeout | 120 seconds |

### Security Audit

The security audit following Git executable hardening reported:

| Severity | Findings |
|---|---:|
| High | 0 |
| Medium | 0 |
| Low | 8 |

The remaining findings concern subprocess usage required for
Git cloning and static analysis. These warnings are retained
rather than suppressed.

Static analysis does not guarantee complete application security.

## Automated Testing

The project includes 93 automated tests covering:

- Repository URL validation
- Python and JavaScript parsing
- Code chunking
- Keyword and vector search
- Dependency graph construction
- LLM provider handling
- Agent planning and execution
- API validation
- Secret redaction
- Security integration
- API rate limiting

## Continuous Integration

GitHub Actions automatically performs:

- Python dependency installation and validation.
- Ruff code quality checks.
- Pytest automated tests.
- Bandit medium and high severity security checks.
- Frontend dependency installation.
- Frontend linting.
- Production build generation.
- Build artifact upload.

The CI workflow runs on Linux using Python 3.11 and Node.js 24.

## Project Structure

```text
CodeNavoAI/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── services/
│   │   ├── tools/
│   │   ├── main.py
│   │   └── mcp_server.py
│   └── tests/
├── benchmarks/
│   ├── baseline_results.csv
│   ├── optimized_results.csv
│   └── retrieval_benchmark.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
├── requirements.txt
└── README.md
```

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

## Example Queries

- Explain the overall architecture of this repository.
- Where is the recommendation algorithm implemented?
- Identify potential security issues and suggest fixes.
- Which modules have the most dependencies?
- Generate unit tests for the authentication service.
- Explain how data flows through the application.

## Current Limitations

- Designed for local, single-user operation.
- Only public GitHub repositories are supported.
- Repository indexes are stored in memory.
- Authentication and multi-user isolation are not implemented.
- Rate limiting is local to each backend process.
- Initial Git download size is not bounded by indexing limits.
- Secret detection is pattern-based and may miss credentials.
- Static dependency analysis may miss dynamic imports.
- Separate analysis operations may inspect different repository
  revisions if the remote repository changes.
- AI responses and generated tests require human verification.
- Source references are not automatically validated.
- Retrieval evaluation uses a small, non-held-out benchmark.

## Future Improvements

- Persistent repository indexing.
- Authentication and isolated user workspaces.
- Distributed rate limiting.
- Commit-pinned repository analysis.
- Cross-repository intelligence.
- Incremental repository indexing.
- Improved retrieval evaluation on unseen repositories.
- Automated citation verification.
- Sandboxed test execution.
- Secure cloud deployment.

## Author

**Dhruv Sisodiya**

B.Tech — Computer Science and Engineering
(Artificial Intelligence and Machine Learning)

Ramrao Adik Institute of Technology,
D. Y. Patil Deemed to be University

GitHub: https://github.com/dhruvsisodiya

---

**CodeNavoAI — Navigate. Understand. Improve.**