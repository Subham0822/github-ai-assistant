from pathlib import Path
from typing import Iterable, List


def get_ignored_dirs() -> List[str]:
    return [
        ".git",
        ".github",
        ".idea",
        ".vscode",
        "node_modules",
        "dist",
        "build",
        "__pycache__",
        ".venv",
        "venv",
    ]


def get_allowed_extensions() -> List[str]:
    return [
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".md",
        ".rst",
        ".txt",
    ]


def should_ignore_path(path: Path, max_bytes: int = 2_000_000) -> bool:
    """
    Additional path-level filtering.
    - Skip if file is larger than `max_bytes`.
    - Skip obvious binary assets by extension.
    """
    binary_exts: Iterable[str] = {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".ico",
        ".pdf",
        ".zip",
        ".tar",
        ".gz",
        ".rar",
        ".7z",
        ".exe",
        ".dll",
    }

    if path.suffix.lower() in binary_exts:
        return True

    try:
        if path.stat().st_size > max_bytes:
            return True
    except OSError:
        return True

    return False

