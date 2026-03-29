from pathlib import Path
from typing import List, Dict, Any, Tuple

from git import Repo, GitCommandError

from utils.cleaner import get_ignored_dirs, get_allowed_extensions, should_ignore_path
from utils.file_loader import load_files_from_directory


BASE_REPO_DIR = Path("repo")


def sanitize_repo_name(repo_url: str) -> str:
    """
    Turn a GitHub URL into a filesystem-friendly key, e.g.
    https://github.com/owner/repo -> owner_repo.
    """
    cleaned = repo_url.rstrip("/").split("/")[-2:]
    key = "_".join(cleaned)
    return key.replace(".", "_").replace(":", "_")


def get_repo_paths(repo_url: str) -> Tuple[Path, str]:
    repo_key = sanitize_repo_name(repo_url)
    local_path = BASE_REPO_DIR / repo_key
    return local_path, repo_key


def clone_repo(repo_url: str, force_reclone: bool = False) -> Tuple[Path, str]:
    """
    Clone the given GitHub repo into repo/<sanitized_name>.
    If the directory already exists and force_reclone is False, reuse it.
    """
    BASE_REPO_DIR.mkdir(parents=True, exist_ok=True)
    local_path, repo_key = get_repo_paths(repo_url)

    if local_path.exists() and not force_reclone:
        return local_path, repo_key

    if local_path.exists() and force_reclone:
        # Simple and safe approach: remove and reclone
        for child in local_path.glob("**/*"):
            if child.is_file():
                child.unlink()
        for child in sorted(local_path.glob("**/*"), reverse=True):
            if child.is_dir():
                child.rmdir()

    try:
        Repo.clone_from(repo_url, local_path)
    except GitCommandError as exc:
        raise RuntimeError(f"Failed to clone repository: {exc}") from exc

    return local_path, repo_key


def load_repository_documents(repo_path: Path) -> List[Dict[str, Any]]:
    """
    Walk the cloned repo and return a list of raw documents:
    {\"path\": str, \"content\": str}
    """
    ignore_dirs = get_ignored_dirs()
    allowed_exts = get_allowed_extensions()

    return load_files_from_directory(
        repo_path,
        allowed_extensions=allowed_exts,
        ignore_dirs=ignore_dirs,
        ignore_predicate=should_ignore_path,
    )


def clone_and_load(repo_url: str, force_reclone: bool = False) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Convenience helper to clone a repo (if needed) and load documents.
    Returns (repo_key, documents).
    """
    repo_path, repo_key = clone_repo(repo_url, force_reclone=force_reclone)
    docs = load_repository_documents(repo_path)
    if not docs:
        raise RuntimeError("No supported files found in the repository.")
    return repo_key, docs

