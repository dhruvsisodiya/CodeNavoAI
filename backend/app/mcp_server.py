import logging
from threading import Lock

from mcp.server.fastmcp import FastMCP

from backend.app.services.fix_service import FixService
from backend.app.services.rag_service import RAGService
from backend.app.services.repository_analyzer import RepositoryAnalyzer
from backend.app.services.repository_architecture import RepositoryArchitecture
from backend.app.services.test_generator import TestGenerator
from backend.app.tools.code_tools import CodeTools

logger = logging.getLogger(__name__)

mcp = FastMCP("CodeNavoAI")

rag_service = None
code_tools = None
analysis_cache = None
architecture_cache = None

lock = Lock()


@mcp.tool()
def index_repository(url: str) -> dict:
    """Download and index a public GitHub repository."""

    global rag_service
    global code_tools
    global analysis_cache
    global architecture_cache

    with lock:

        service = RAGService()
        result = service.index_repository(url)

        rag_service = service
        code_tools = CodeTools(service)

        analysis_cache = None
        architecture_cache = None

        return result


@mcp.tool()
def search_code(query: str, top_k: int = 5) -> dict:
    """Search the indexed repository for relevant code."""

    with lock:

        if code_tools is None:
            return {"error": "Index a repository first"}

        return code_tools.search_code(
            query,
            max(1, min(top_k, 20)),
        )


@mcp.tool()
def explain_code(question: str, top_k: int = 5) -> dict:
    """Explain repository code with AI and citations."""

    with lock:

        if code_tools is None:
            return {"error": "Index a repository first"}

        return code_tools.explain_code(
            question,
            max(1, min(top_k, 20)),
        )


@mcp.tool()
def repository_info() -> dict:
    """Return information about the indexed repository."""

    with lock:

        if code_tools is None:
            return {"indexed": False}

        return code_tools.repository_info()


def get_analysis():

    global analysis_cache

    if rag_service is None:
        return {"error": "Index a repository first"}

    if analysis_cache is None:

        analysis_cache = (
            RepositoryAnalyzer().analyze_repository(
                rag_service.repository
            )
        )

    return analysis_cache


@mcp.tool()
def analyze_repository() -> dict:
    """Detect potential security and code quality issues."""

    with lock:

        try:
            return get_analysis()

        except Exception as error:  # noqa: BLE001

            logger.warning(
                "Repository analysis failed: %s",
                type(error).__name__,
            )

            return {"error": "Repository analysis failed"}


@mcp.tool()
def suggest_fixes(max_issues: int = 5) -> dict:
    """Suggest fixes for static analysis findings."""

    with lock:

        try:

            analysis = get_analysis()

            if "error" in analysis:
                return analysis

            recommendations = FixService().suggest_fixes(
                analysis.get("issues", []),
                max_issues=max(1, min(max_issues, 10)),
            )

            return {
                "repository": rag_service.repository,
                **recommendations,
            }

        except Exception as error:  # noqa: BLE001

            logger.warning(
                "Fix recommendation failed: %s",
                type(error).__name__,
            )

            return {"error": "Fix recommendation failed"}


@mcp.tool()
def analyze_architecture() -> dict:
    """Build a repository dependency graph."""

    global architecture_cache

    with lock:

        if rag_service is None:
            return {"error": "Index a repository first"}

        try:

            if architecture_cache is None:

                architecture_cache = (
                    RepositoryArchitecture().analyze_repository(
                        rag_service.repository
                    )
                )

            return architecture_cache

        except Exception as error:  # noqa: BLE001

            logger.warning(
                "Architecture analysis failed: %s",
                type(error).__name__,
            )

            return {"error": "Architecture analysis failed"}


@mcp.tool()
def generate_tests(question: str, top_k: int = 5) -> dict:
    """Generate illustrative unit tests from repository code."""

    with lock:

        if rag_service is None:
            return {"error": "Index a repository first"}

        try:

            retrieved = rag_service.retrieve(
                question,
                top_k=max(1, min(top_k, 5)),
            )

            return TestGenerator().generate_tests(
                question,
                retrieved.get("sources", []),
            )

        except Exception as error:  # noqa: BLE001

            logger.warning(
                "Test generation failed: %s",
                type(error).__name__,
            )

            return {"error": "Test generation failed"}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")