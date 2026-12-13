from unittest.mock import Mock

from backend.app.agents.planner import AgentPlanner


def create_planner(answer):
    planner = AgentPlanner()

    planner.llm.generate = Mock(
        return_value={"answer": answer}
    )

    return planner


def test_single_action():
    planner = create_planner('["explain_code"]')

    assert planner.plan_steps("Explain code") == [
        "explain_code"
    ]


def test_multiple_actions():
    planner = create_planner(
        '["analyze_architecture", "generate_tests"]'
    )

    assert planner.plan_steps("Analyze and test") == [
        "analyze_architecture",
        "generate_tests",
    ]


def test_duplicate_actions():
    planner = create_planner(
        '["search_code", "search_code"]'
    )

    assert planner.plan_steps("Search") == ["search_code"]


def test_invalid_action():
    planner = create_planner('["delete_repository"]')

    assert planner.plan_steps("Invalid") == ["explain_code"]


def test_invalid_json():
    planner = create_planner("Not valid JSON")

    assert planner.plan_steps("Explain") == ["explain_code"]


def test_markdown_json():
    planner = create_planner(
        '```json\n["generate_tests"]\n```'
    )

    assert planner.plan_steps("Generate tests") == [
        "generate_tests"
    ]