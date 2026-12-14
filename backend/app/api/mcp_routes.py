from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from backend.app.agents.code_agent import CodeAgent
from backend.app.services.mcp_client import MCPClient
from backend.app.services.rate_limiter import limiter

router = APIRouter(
    prefix="/api",
    tags=["CodeNavoAI"],
)

client = MCPClient()


class RepositoryRequest(BaseModel):
    url: str = Field(min_length=1, max_length=500)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)


class FixRequest(BaseModel):
    max_issues: int = Field(default=5, ge=1, le=10)


async def execute_tool(name, arguments):

    try:
        result = await client.call_tool(name, arguments)

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="MCP service unavailable or tool execution failed",
        ) from error

    if "error" in result:
        raise HTTPException(
            status_code=400,
            detail=result["error"],
        )

    return result


@router.post("/index")
@limiter.limit("3/minute")
async def index_repository(
    request: Request,
    payload: RepositoryRequest,
):

    return await execute_tool(
        "index_repository",
        {"url": payload.url},
    )


@router.get("/repository")
@limiter.limit("60/minute")
async def repository_info(request: Request):

    return await execute_tool(
        "repository_info",
        {},
    )


@router.post("/search")
@limiter.limit("30/minute")
async def search_code(
    request: Request,
    payload: QuestionRequest,
):

    return await execute_tool(
        "search_code",
        {
            "query": payload.question,
            "top_k": payload.top_k,
        },
    )


@router.post("/ask")
@limiter.limit("10/minute")
async def ask_repository(
    request: Request,
    payload: QuestionRequest,
):

    return await execute_tool(
        "explain_code",
        {
            "question": payload.question,
            "top_k": payload.top_k,
        },
    )


@router.get("/analysis")
@limiter.limit("5/minute")
async def analyze_repository(request: Request):

    return await execute_tool(
        "analyze_repository",
        {},
    )


@router.post("/fixes")
@limiter.limit("5/minute")
async def suggest_fixes(
    request: Request,
    payload: FixRequest,
):

    return await execute_tool(
        "suggest_fixes",
        {"max_issues": payload.max_issues},
    )


@router.get("/architecture")
@limiter.limit("5/minute")
async def architecture(request: Request):

    return await execute_tool(
        "analyze_architecture",
        {},
    )


@router.post("/tests")
@limiter.limit("5/minute")
async def generate_tests(
    request: Request,
    payload: QuestionRequest,
):

    return await execute_tool(
        "generate_tests",
        {
            "question": payload.question,
            "top_k": min(payload.top_k, 5),
        },
    )


@router.get("/tools")
@limiter.limit("30/minute")
async def available_tools(request: Request):

    try:
        return await client.list_tools()

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="MCP service unavailable",
        ) from error


@router.post("/agent")
@limiter.limit("5/minute")
async def run_agent(
    request: Request,
    payload: QuestionRequest,
):

    try:
        return await CodeAgent().run(
            payload.question,
        )

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="Agent execution failed",
        ) from error