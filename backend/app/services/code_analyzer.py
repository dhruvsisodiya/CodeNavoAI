import json
import subprocess
import sys
from pathlib import Path

from backend.app.services.security import redact_secrets


class CodeAnalyzer:

    def run_tool(self, command):

        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )

        if result.returncode not in (0, 1):
            raise RuntimeError("Static analysis failed")

        return json.loads(result.stdout)

    def analyze_security(self, repo_path):

        results = self.run_tool([
            sys.executable,
            "-m",
            "bandit",
            "-r",
            str(repo_path),
            "-f",
            "json",
            "-q",
        ])

        issues = []

        for issue in results.get("results", []):

            message = redact_secrets(issue["issue_text"])

            if issue["test_id"] in {"B105", "B106", "B107"}:
                message = "Possible hardcoded credential detected."

            issues.append({
                "tool": "Bandit",
                "category": "security",
                "file": Path(issue["filename"]).relative_to(
                    repo_path
                ).as_posix(),
                "line": issue["line_number"],
                "severity": issue["issue_severity"],
                "confidence": issue["issue_confidence"],
                "message": message,
                "rule": issue["test_id"],
            })

        return issues

    def analyze_quality(self, repo_path):

        results = self.run_tool([
            sys.executable,
            "-m",
            "ruff",
            "check",
            str(repo_path),
            "--isolated",
            "--no-cache",
            "--output-format",
            "json",
        ])

        issues = []

        for issue in results:

            issues.append({
                "tool": "Ruff",
                "category": "code_quality",
                "file": Path(issue["filename"]).relative_to(
                    repo_path
                ).as_posix(),
                "line": issue["location"]["row"],
                "severity": "UNCLASSIFIED",
                "message": redact_secrets(issue["message"]),
                "rule": issue["code"],
            })

        return issues

    def analyze(self, repo_path):

        repo_path = Path(repo_path).resolve()

        if not repo_path.is_dir():
            raise ValueError("Invalid repository directory")

        security = self.analyze_security(repo_path)
        quality = self.analyze_quality(repo_path)

        return {
            "total_issues": len(security) + len(quality),
            "security_issues": len(security),
            "quality_issues": len(quality),
            "issues": security + quality,
        }