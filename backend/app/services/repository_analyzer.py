import os
import subprocess
import tempfile
from pathlib import Path

from backend.app.services.code_analyzer import CodeAnalyzer
from backend.app.services.git_utils import get_git_executable
from backend.app.services.repository import scan_repository, validate_github_url


class RepositoryAnalyzer:

    def __init__(self):
        self.analyzer = CodeAnalyzer()

    def analyze_repository(self, url: str):

        validated_url = validate_github_url(url)

        with tempfile.TemporaryDirectory() as temp_dir:

            repo_path = Path(temp_dir) / "repository"
            analysis_path = Path(temp_dir) / "analysis"

            analysis_path.mkdir()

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

            python_files = [
                file for file in files
                if file["language"] == "Python"
            ]

            for file in python_files:

                source = repo_path / file["path"]
                destination = analysis_path / file["path"]

                destination.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                destination.write_bytes(source.read_bytes())

            if not python_files:
                return {
                    "repository": validated_url,
                    "status": "no_python_files",
                    "total_issues": 0,
                    "security_issues": 0,
                    "quality_issues": 0,
                    "issues": [],
                }

            result = self.analyzer.analyze(analysis_path)

            return {
                "repository": validated_url,
                "total_files": len(files),
                "analyzed_files": len(python_files),
                "languages": languages,
                "status": "success",
                **result,
            }
