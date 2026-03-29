from pathlib import Path
from typing import Callable, Iterable, List, Dict, Any, Optional


def safe_read_text(path: Path, encoding: str = "utf-8") -> str:
    """
    Read text from a file, handling encoding issues gracefully.
    """
    try:
        return path.read_text(encoding=encoding)
    except UnicodeDecodeError:
        # Fallback: ignore errors to still get usable content
        return path.read_text(encoding=encoding, errors="ignore")


def load_files_from_directory(
    root: Path,
    allowed_extensions: Iterable[str],
    ignore_dirs: Iterable[str],
    ignore_predicate: Optional[Callable[[Path], bool]] = None,
) -> List[Dict[str, Any]]:
    """
    Walk `root` and load files that match allowed_extensions, skipping
    directories in ignore_dirs and any paths filtered by ignore_predicate.
    Returns a list of dicts: {\"path\": str, \"content\": str}.
    """
    allowed_exts = {ext.lower() for ext in allowed_extensions}
    ignore_dirs_set = {name.lower() for name in ignore_dirs}
    documents: List[Dict[str, Any]] = []

    for path in root.rglob("*"):
        if path.is_dir():
            if path.name.lower() in ignore_dirs_set:
                # Skip walking this directory
                continue
            continue

        if ignore_predicate and ignore_predicate(path):
            continue

        if path.suffix.lower() not in allowed_exts:
            continue

        content = safe_read_text(path)
        if not content.strip():
            continue

        documents.append(
            {
                "path": str(path.relative_to(root)),
                "content": content,
            }
        )

    return documents

