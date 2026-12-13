import subprocess

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.app.services.repository import ingest_repository


app = FastAPI(
    title="CodeNavoAI",
    description="Agentic Codebase Intelligence Platform",
    version="0.1.0"
)


class RepositoryRequest(BaseModel):
    url: str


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
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Repository download timed out"
        )

    except subprocess.CalledProcessError:
        raise HTTPException(
            status_code=400,
            detail="Unable to clone repository"
        )