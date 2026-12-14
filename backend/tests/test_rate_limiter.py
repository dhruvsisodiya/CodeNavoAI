from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from backend.app.api import mcp_routes
from backend.app.main import app
from backend.app.services.rate_limiter import limiter


@pytest.fixture(autouse=True)
def reset_rate_limits():
    limiter.reset()
    yield
    limiter.reset()


def test_index_rate_limit(monkeypatch):

    mock = AsyncMock(
        return_value={"status": "indexed"}
    )

    monkeypatch.setattr(
        mcp_routes.client,
        "call_tool",
        mock,
    )

    client = TestClient(app)

    payload = {
        "url": "https://github.com/example/project"
    }

    for _ in range(3):
        response = client.post(
            "/api/index",
            json=payload,
        )
        assert response.status_code == 200

    response = client.post(
        "/api/index",
        json=payload,
    )

    assert response.status_code == 429
    assert mock.await_count == 3


def test_chat_rate_limit(monkeypatch):

    mock = AsyncMock(
        return_value={"answer": "Test answer"}
    )

    monkeypatch.setattr(
        mcp_routes.client,
        "call_tool",
        mock,
    )

    client = TestClient(app)

    for _ in range(10):
        response = client.post(
            "/api/ask",
            json={"question": "Explain this code"},
        )
        assert response.status_code == 200

    response = client.post(
        "/api/ask",
        json={"question": "Explain this code"},
    )

    assert response.status_code == 429
    assert mock.await_count == 10


def test_health_not_rate_limited():

    client = TestClient(app)

    for _ in range(65):
        response = client.get("/health")
        assert response.status_code == 200