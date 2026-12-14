from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from backend.app.api.mcp_routes import router
from backend.app.services.rate_limiter import limiter

app = FastAPI(
    title="CodeNavoAI",
    description="Agentic Codebase Intelligence Platform",
    version="0.5.0",
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def home():

    return {
        "project": "CodeNavoAI",
        "message": "Navigate. Understand. Improve.",
        "version": "0.5.0",
        "status": "running",
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
    }