from unittest.mock import patch

import pytest

from backend.app.services import repository
from backend.app.services.code_analyzer import CodeAnalyzer


def test_sensitive_files_excluded(tmp_path):

    (tmp_path / ".ENV").write_text("SECRET=test")
    (tmp_path / "credentials.json").write_text("{}")
    (tmp_path / "private.pem").write_text("private")
    (tmp_path / "main.py").write_text("print('hello')")

    files, _ = repository.scan_repository(tmp_path)

    assert [file["path"] for file in files] == ["main.py"]


def test_repository_size_limit(tmp_path, monkeypatch):

    monkeypatch.setattr(repository, "MAX_TOTAL_SIZE", 10)

    (tmp_path / "main.py").write_text("x" * 20)

    with pytest.raises(ValueError, match="size limit"):
        repository.scan_repository(tmp_path)


def test_oversized_file_excluded(tmp_path, monkeypatch):

    monkeypatch.setattr(repository, "MAX_FILE_SIZE", 10)

    (tmp_path / "large.py").write_text("x" * 20)

    files, _ = repository.scan_repository(tmp_path)

    assert files == []


def test_ingestion_redacts_credentials():

    def fake_clone(command, **kwargs):
        from pathlib import Path

        destination = Path(command[-1])
        destination.mkdir()

        (destination / "main.py").write_text(
            'password = "example-secret-value"\n'
        )

    with patch(
        "backend.app.services.repository.subprocess.run",
        side_effect=fake_clone,
    ), patch(
        "backend.app.services.repository.get_git_executable",
        return_value="git",
    ):
        result = repository.ingest_repository(
            "https://github.com/example/project"
        )

    assert result["total_chunks"] > 0

    for chunk in result["chunks"]:
        assert "example-secret-value" not in chunk["code"]
        assert "[REDACTED]" in chunk["code"]


def test_static_analysis_hides_password(tmp_path):

    analyzer = CodeAnalyzer()

    finding = {
        "filename": str(tmp_path / "main.py"),
        "line_number": 1,
        "issue_severity": "LOW",
        "issue_confidence": "MEDIUM",
        "issue_text": "Possible hardcoded password: example-secret",
        "test_id": "B105",
    }

    with patch.object(
        analyzer,
        "run_tool",
        return_value={"results": [finding]},
    ):
        issues = analyzer.analyze_security(tmp_path)

    assert "example-secret" not in issues[0]["message"]
    assert issues[0]["rule"] == "B105"