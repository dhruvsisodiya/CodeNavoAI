import shutil
from pathlib import Path


def get_git_executable():
    executable = shutil.which("git")

    if executable is None:
        raise RuntimeError("Git is not installed")

    path = Path(executable).resolve()

    if not path.is_file():
        raise RuntimeError("Invalid Git executable")

    return str(path)