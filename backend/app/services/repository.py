import os
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from backend.app.services.chunker import chunk_text
from backend.app.services.git_utils import get_git_executable
from backend.app.services.js_parser import parse_js_code
from backend.app.services.parser import parse_python_code
from backend.app.services.security import (
    is_sensitive_file,
    redact_secrets,
)

IGNORED_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    ".venv-1",
    "venv",
    "dist",
    "build",
}

LANGUAGES = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".jsx": "React",
    ".tsx": "TypeScript React",
    ".java": "Java",
    ".cpp": "C++",
    ".c": "C",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL",
    ".json": "JSON",
    ".md": "Markdown",
}

MAX_FILES = 5000
MAX_FILE_SIZE = 1024 * 1024
MAX_TOTAL_SIZE = 20 * 1024 * 1024
MAX_CHUNKS = 20000


def validate_github_url(url: str):
    parsed = urlparse(url)

    if (
        parsed.scheme != "https"
        or parsed.netloc != "github.com"
        or parsed.query
        or parsed.fragment
        or not re.fullmatch(
            r"/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?",
            parsed.path,
        )
    ):
        raise ValueError("Invalid GitHub repository URL")

    owner, repo = parsed.path.strip("/").split("/")
    repo = repo.removesuffix(".git")

    if owner in {".", ".."} or repo in {"", ".", ".."}:
        raise ValueError("Invalid repository name")

    return f"https://github.com/{owner}/{repo}.git"


def scan_repository(repo_path: Path):
    files = []
    languages = {}
    total_size = 0

    for root, dirs, filenames in os.walk(repo_path):
        dirs[:] = sorted(
            d for d in dirs
            if d.lower() not in IGNORED_DIRS
            and not (Path(root) / d).is_symlink()
        )

        for filename in sorted(filenames):
            file_path = Path(root) / filename

            if file_path.is_symlink():
                continue

            if is_sensitive_file(file_path):
                continue

            extension = file_path.suffix.lower()

            if extension not in LANGUAGES:
                continue

            size = file_path.stat().st_size

            if size > MAX_FILE_SIZE:
                continue

            if total_size + size > MAX_TOTAL_SIZE:
                raise ValueError(
                    "Repository exceeds indexing size limit"
                )

            language = LANGUAGES[extension]

            files.append({
                "path": file_path.relative_to(
                    repo_path
                ).as_posix(),
                "language": language,
                "size": size,
            })

            total_size += size

            languages[language] = (
                languages.get(language, 0) + 1
            )

            if len(files) >= MAX_FILES:
                return files, languages

    return files, languages


def ingest_repository(url: str):
    validated_url = validate_github_url(url)

    with tempfile.TemporaryDirectory() as temp_dir:
        repo_path = Path(temp_dir) / "repository"

        subprocess.run(
            [
                get_git_executable(),
                "-c", "credential.helper=",
                "-c", "http.followRedirects=false",
                "clone",
                "--depth", "1",
                "--single-branch",
                "--no-tags",
                "--",
                validated_url,
                str(repo_path),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
            env={
                **os.environ,
                "GIT_TERMINAL_PROMPT": "0",
            },
        )

        files, languages = scan_repository(repo_path)

        chunks = []

        for file in files:
            file_path = repo_path / file["path"]
            language = file["language"]

            source = file_path.read_text(
                encoding="utf-8",
                errors="replace",
            )

            file_chunks = chunk_text(
                source,
                file["path"],
                language,
            )

            if language == "Python":
                file_chunks.extend(
                    parse_python_code(
                        source,
                        file["path"],
                    )
                )

            elif language in {
                "JavaScript",
                "TypeScript",
                "React",
                "TypeScript React",
            }:
                file_chunks.extend(
                    parse_js_code(
                        source,
                        file["path"],
                        language,
                    )
                )

            for chunk in file_chunks:
                chunk["code"] = redact_secrets(
                    chunk["code"]
                )

                chunk["name"] = redact_secrets(
                    chunk.get("name", "")
                )

            if len(chunks) + len(file_chunks) > MAX_CHUNKS:
                raise ValueError(
                    "Repository exceeds chunk limit"
                )

            chunks.extend(file_chunks)

        return {
            "repository": validated_url,
            "total_files": len(files),
            "languages": languages,
            "files": files,
            "total_chunks": len(chunks),
            "chunks": chunks,
            "status": "success",
        }
