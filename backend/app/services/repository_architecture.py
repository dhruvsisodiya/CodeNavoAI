import os
import subprocess
import tempfile

from pathlib import Path

from backend.app.services.repository import (
    validate_github_url,
    scan_repository
)

from backend.app.services.architecture_service import (
    ArchitectureService
)


class RepositoryArchitecture:

    def __init__(self):
        self.architecture_service = ArchitectureService()

    def analyze_repository(self, url: str):

        validated_url = validate_github_url(url)

        with tempfile.TemporaryDirectory() as temp_dir:

            repo_path = Path(temp_dir) / "repository"

            subprocess.run(
                [
                    "git",
                    "clone",
                    "--depth",
                    "1",
                    "--single-branch",
                    "--",
                    validated_url,
                    str(repo_path)
                ],
                check=True,
                capture_output=True,
                text=True,
                timeout=120,
                env={
                    **os.environ,
                    "GIT_TERMINAL_PROMPT": "0"
                }
            )

            files, languages = scan_repository(repo_path)

            sources = {}

            for file in files:

                if file["language"] != "Python":
                    continue

                file_path = repo_path / file["path"]

                sources[file["path"]] = file_path.read_text(
                    encoding="utf-8",
                    errors="replace"
                )

            architecture = (
                self.architecture_service.build_graph(sources)
            )

            return {
                "repository": validated_url,
                "status": "success",
                "languages": languages,
                **architecture
            }