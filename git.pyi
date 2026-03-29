from __future__ import annotations

from typing import Any, Optional


class GitCommandError(Exception):
    """
    Minimal type stub for GitPython's GitCommandError.

    This file exists to satisfy Cursor/Pylance when it can't resolve `git`
    during static analysis. It does not affect runtime imports.
    """

    command: str
    status: int
    stderr: Optional[str]


class Repo:
    """
    Minimal type stub for GitPython's Repo.

    Only includes the APIs used in this project.
    """

    @classmethod
    def clone_from(cls, url: str, to_path: Any, *args: Any, **kwargs: Any) -> "Repo": ...

