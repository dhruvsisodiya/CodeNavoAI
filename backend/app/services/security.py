import re
from pathlib import Path

SENSITIVE_FILENAMES = {
    "credentials.json",
    "secrets.json",
    "service-account.json",
    "service_account.json",
    "id_rsa",
    "id_ed25519",
    ".npmrc",
    ".pypirc",
}

SENSITIVE_EXTENSIONS = {
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".keystore",
}

SECRET_PATTERNS = (
    r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"AIza[0-9A-Za-z_-]{35}",
    r"gsk_[A-Za-z0-9]{20,}",
    r"sk-[A-Za-z0-9_-]{20,}",
    r"AKIA[A-Z0-9]{16}",
)

ASSIGNMENT_PATTERN = re.compile(
    r"""(?i)(\b(?:api[_-]?key|password|passwd|"""
    r"""secret|access[_-]?token|auth[_-]?token)"""
    r"""\b["']?\s*[:=]\s*)(["'])([^"'\r\n]+)(\2)"""
)


def is_sensitive_file(path):
    path = Path(path)
    name = path.name.lower()

    return (
        name.startswith(".env")
        or name in SENSITIVE_FILENAMES
        or path.suffix.lower() in SENSITIVE_EXTENSIONS
    )


def redact_secrets(text):
    for pattern in SECRET_PATTERNS:
        text = re.sub(pattern, "[REDACTED]", text)

    text = ASSIGNMENT_PATTERN.sub(
        lambda match: (
            match.group(1)
            + match.group(2)
            + "[REDACTED]"
            + match.group(4)
        ),
        text,
    )

    return text