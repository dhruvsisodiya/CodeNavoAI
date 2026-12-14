import pytest

from backend.app.services.security import (
    is_sensitive_file,
    redact_secrets,
)


@pytest.mark.parametrize(
    "filename",
    [
        ".env",
        ".env.production",
        ".ENV",
        "credentials.json",
        "secrets.json",
        "private.pem",
        "private.key",
        "id_rsa",
    ],
)
def test_sensitive_files(filename):
    assert is_sensitive_file(filename)


@pytest.mark.parametrize(
    "filename",
    [
        "main.py",
        "App.jsx",
        "README.md",
        "package.json",
    ],
)
def test_normal_files(filename):
    assert not is_sensitive_file(filename)


def test_password_redaction():
    text = 'password = "example-value"'
    assert "example-value" not in redact_secrets(text)


def test_api_key_redaction():
    text = 'api_key = "example-value"'
    assert "[REDACTED]" in redact_secrets(text)


def test_token_redaction():
    token = "ghp_" + "a" * 36
    assert token not in redact_secrets(token)


def test_normal_code_preserved():
    text = "def calculate(a, b): return a + b"
    assert redact_secrets(text) == text


def test_line_numbers_preserved():
    text = 'password = "example"\nprint("hello")'

    assert (
        redact_secrets(text).count("\n")
        == text.count("\n")
    )