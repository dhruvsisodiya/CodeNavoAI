import subprocess
from threading import Lock

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.repository import ingest_repository
from backend.app.services.rag_service import RAGService


app = FastAPI(
    title="CodeNavoAI",
    description="Agentic Codebase Intelligence Platform",
    version="0.3.0"
)

rag_service = None
rag_lock = Lock()


class RepositoryRequest(BaseModel):
    url: str


class SearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)


@app.get("/")
def home():
    return {
        "project": "CodeNavoAI",
        "message": "Navigate. Understand. Improve.",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/repository/ingest")
def repository_ingestion(request: RepositoryRequest):
    try:
        return ingest_repository(request.url)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Download timed out")

    except subprocess.CalledProcessError:
        raise HTTPException(status_code=400, detail="Unable to clone repository")


@app.post("/repository/index")
def index_repository(request: RepositoryRequest):
    global rag_service

    try:
        with rag_lock:
            service = RAGService()
            result = service.index_repository(request.url)
            rag_service = service

            return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Download timed out")

    except subprocess.CalledProcessError:
        raise HTTPException(status_code=400, detail="Unable to clone repository")


@app.post("/search")
def search_repository(request: SearchRequest):
    with rag_lock:
        if rag_service is None:
            raise HTTPException(
                status_code=400,
                detail="Index a repository first"
            )

        return rag_service.retrieve(
            request.question,
            request.top_k
        )


@app.post("/ask")
def ask_repository(request: SearchRequest):
    with rag_lock:
        if rag_service is None:
            raise HTTPException(
                status_code=400,
                detail="Index a repository first"
            )

        try:
            return rag_service.ask(
                request.question,
                request.top_k
            )

        except RuntimeError:
            raise HTTPException(
                status_code=503,
                detail="AI providers are currently unavailable"
            )