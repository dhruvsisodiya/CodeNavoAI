from unittest.mock import Mock

import httpx
import pytest

from backend.app.services.llm_service import LLMService


def create_service():
    service = LLMService()

    service.gemini_key = "fake-key"
    service.groq_key = "fake-key"

    return service


def test_primary_provider():
    service = create_service()

    service.call_gemini = Mock(return_value="Gemini response")
    service.call_groq = Mock(return_value="Groq response")

    result = service.generate("Hello")

    assert result["provider"] == "gemini"
    assert result["answer"] == "Gemini response"

    service.call_groq.assert_not_called()


def test_provider_fallback():
    service = create_service()

    service.call_gemini = Mock(
        side_effect=httpx.ConnectError("Connection failed")
    )

    service.call_groq = Mock(return_value="Fallback response")

    result = service.generate("Hello")

    assert result["provider"] == "groq"


def test_empty_response_fallback():
    service = create_service()

    service.call_gemini = Mock(return_value="")
    service.call_groq = Mock(return_value="Valid response")

    result = service.generate("Hello")

    assert result["provider"] == "groq"


def test_no_api_keys():
    service = create_service()

    service.gemini_key = None
    service.groq_key = None

    with pytest.raises(RuntimeError):
        service.generate("Hello")


def test_all_providers_fail():
    service = create_service()

    service.call_gemini = Mock(
        side_effect=httpx.ConnectError("Failed")
    )

    service.call_groq = Mock(
        side_effect=httpx.ConnectError("Failed")
    )

    with pytest.raises(RuntimeError):
        service.generate("Hello")