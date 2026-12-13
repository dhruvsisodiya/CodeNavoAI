from fastapi import FastAPI

app = FastAPI(
    title="CodeNavoAI",
    description="Agentic Codebase Intelligence Platform",
    version="0.1.0"
)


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