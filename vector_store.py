from pathlib import Path
from typing import List, Tuple

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


BASE_INDEX_DIR = Path("data") / "faiss_index"


def get_index_path(repo_key: str) -> Path:
    return BASE_INDEX_DIR / repo_key


def build_faiss_index(
    docs: List[Document],
    embeddings: Embeddings,
    repo_key: str,
) -> FAISS:
    """
    Build a FAISS index from documents and persist it to disk.
    """
    BASE_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    index_path = get_index_path(repo_key)
    vs = FAISS.from_documents(docs, embeddings)
    vs.save_local(str(index_path))
    return vs


def load_faiss_index(
    embeddings: Embeddings,
    repo_key: str,
) -> Tuple[FAISS, bool]:
    """
    Load an existing FAISS index for the repo_key.
    Returns (vector_store, exists_flag).
    """
    index_path = get_index_path(repo_key)
    if not index_path.exists():
        return FAISS.from_documents([], embeddings), False
    vs = FAISS.load_local(
        str(index_path),
        embeddings,
        allow_dangerous_deserialization=True,
    )
    return vs, True

