import sys
from contextlib import redirect_stdout
from threading import Lock

from mcp.server.fastmcp import FastMCP

from backend.app.services.rag_service import RAGService
from backend.app.tools.code_tools import CodeTools


mcp = FastMCP("CodeNavoAI")

rag_service = None
code_tools = None
lock = Lock()


@mcp.tool()
def index_repository(url: str) -> dict:
    """Download and index a public GitHub repository."""

    global rag_service, code_tools

    with lock:
        with redirect_stdout(sys.stderr):
            print("Loading embedding model...", file=sys.stderr)

            service = RAGService()

            print("Indexing repository...", file=sys.stderr)

            result = service.index_repository(url)

            rag_service = service
            code_tools = CodeTools(service)

            print("Indexing completed.", file=sys.stderr)

        return result


@mcp.tool()
def search_code(query: str, top_k: int = 5) -> dict:
    """Search the indexed repository for relevant code."""

    with lock:
        if code_tools is None:
            return {"error": "Index a repository first"}

        with redirect_stdout(sys.stderr):
            return code_tools.search_code(
                query,
                max(1, min(top_k, 20))
            )


@mcp.tool()
def explain_code(question: str, top_k: int = 5) -> dict:
    """Explain repository code using AI and source citations."""

    with lock:
        if code_tools is None:
            return {"error": "Index a repository first"}

        with redirect_stdout(sys.stderr):
            return code_tools.explain_code(
                question,
                max(1, min(top_k, 20))
            )


@mcp.tool()
def repository_info() -> dict:
    """Return information about the indexed repository."""

    with lock:
        if code_tools is None:
            return {"indexed": False}

        return code_tools.repository_info()


if __name__ == "__main__":
    mcp.run(transport="streamable-http")