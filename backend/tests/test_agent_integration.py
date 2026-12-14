import asyncio
from unittest.mock import AsyncMock, Mock

from backend.app.agents.code_agent import CodeAgent


def create_agent(actions, responses):
    agent = CodeAgent()

    agent.planner.plan_steps = Mock(return_value=actions)

    agent.mcp_client.call_tool = AsyncMock(
        side_effect=responses
    )

    return agent


def test_repository_information():
    agent = create_agent(
        ["repository_info"],
        [
            {
                "indexed": True,
                "repository": "https://github.com/example/project"
            }
        ]
    )

    result = asyncio.run(agent.run("Repository information"))

    assert result["indexed"] is True
    assert len(result["results"]) == 1


def test_code_search():
    agent = create_agent(
        ["search_code"],
        [
            {"indexed": True},
            {
                "sources": [
                    {"file": "main.py", "code": "print('hello')"}
                ]
            }
        ]
    )

    result = asyncio.run(agent.run("Find main function"))

    assert len(result["sources"]) == 1
    assert result["sources"][0]["file"] == "main.py"


def test_code_explanation():
    agent = create_agent(
        ["explain_code"],
        [
            {"indexed": True},
            {
                "answer": "This function processes data.",
                "provider": "gemini",
                "sources": []
            }
        ]
    )

    result = asyncio.run(agent.run("Explain the code"))

    assert "processes data" in result["answer"]
    assert result["provider"] == "gemini"


def test_multi_step_agent():
    agent = create_agent(
        ["analyze_repository", "suggest_fixes"],
        [
            {"indexed": True},
            {
                "status": "success",
                "analyzed_files": 5,
                "total_issues": 2,
                "security_issues": 1,
                "quality_issues": 1
            },
            {
                "answer": "Improve input validation.",
                "provider": "groq"
            }
        ]
    )

    result = asyncio.run(agent.run("Analyze and fix issues"))

    assert len(result["results"]) == 2
    assert result["current_step"] == 2
    assert "Improve input validation" in result["answer"]


def test_no_indexed_repository():
    agent = create_agent(
        ["search_code"],
        [{"indexed": False}]
    )

    result = asyncio.run(agent.run("Find code"))

    assert result["indexed"] is False
    assert agent.mcp_client.call_tool.call_count == 1


def test_tool_failure():
    agent = create_agent(
        ["search_code"],
        [
            {"indexed": True},
            RuntimeError("Connection failed")
        ]
    )

    result = asyncio.run(agent.run("Find code"))

    assert "error" in result["results"][0]["result"]


def test_architecture_analysis():
    agent = create_agent(
        ["analyze_architecture"],
        [
            {"indexed": True},
            {
                "total_nodes": 5,
                "total_edges": 4,
                "circular_dependencies": []
            }
        ]
    )

    result = asyncio.run(agent.run("Analyze architecture"))

    assert result["architecture"]["total_nodes"] == 5


def test_unit_test_generation():
    agent = create_agent(
        ["generate_tests"],
        [
            {"indexed": True},
            {
                "answer": "def test_example(): pass",
                "provider": "gemini",
                "sources": [],
                "executed": False
            }
        ]
    )

    result = asyncio.run(agent.run("Generate tests"))

    assert "test_example" in result["answer"]