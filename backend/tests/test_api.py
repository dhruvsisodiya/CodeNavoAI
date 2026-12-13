from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "CodeNavoAI"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_invalid_repository_request():
    response = client.post(
        "/api/index",
        json={"url": ""},
    )

    assert response.status_code == 422


def test_invalid_question():
    response = client.post(
        "/api/ask",
        json={"question": ""},
    )

    assert response.status_code == 422


def test_invalid_top_k():
    response = client.post(
        "/api/search",
        json={
            "question": "Find functions",
            "top_k": 100,
        },
    )

    assert response.status_code == 422


def test_invalid_fix_limit():
    response = client.post(
        "/api/fixes",
        json={"max_issues": 100},
    )

    assert response.status_code == 422