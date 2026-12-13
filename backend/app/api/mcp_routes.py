from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.mcp_client import MCPClient
from backend.app.agents.code_agent import CodeAgent


router = APIRouter(
    prefix="/api",
    tags=["CodeNavoAI"]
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
            detail="MCP service unavailable or tool execution failed"
        ) from error

    if "error" in result:
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

    return result


@router.post("/index")
async def index_repository(request: RepositoryRequest):

    return await execute_tool(
        "index_repository",
        {"url": request.url}
    )


@router.get("/repository")
async def repository_info():

    return await execute_tool(
        "repository_info",
        {}
    )


@router.post("/search")
async def search_code(request: QuestionRequest):

    return await execute_tool(
        "search_code",
        {
            "query": request.question,
            "top_k": request.top_k
        }
    )


@router.post("/ask")
async def ask_repository(request: QuestionRequest):

    return await execute_tool(
        "explain_code",
        {
            "question": request.question,
            "top_k": request.top_k
        }
    )


@router.get("/analysis")
async def analyze_repository():

    return await execute_tool(
        "analyze_repository",
        {}
    )


@router.post("/fixes")
async def suggest_fixes(request: FixRequest):

    return await execute_tool(
        "suggest_fixes",
        {"max_issues": request.max_issues}
    )


@router.get("/architecture")
async def architecture():

    return await execute_tool(
        "analyze_architecture",
        {}
    )


@router.post("/tests")
async def generate_tests(request: QuestionRequest):

    return await execute_tool(
        "generate_tests",
        {
            "question": request.question,
            "top_k": min(request.top_k, 5)
        }
    )


@router.get("/tools")
async def available_tools():

    try:
        return await client.list_tools()

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="MCP service unavailable"
        ) from error


@router.post("/agent")
async def run_agent(request: QuestionRequest):

    try:
        return await CodeAgent().run(
            request.question
        )

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="Agent execution failed"
        ) from error