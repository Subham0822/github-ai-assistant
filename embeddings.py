from functools import lru_cache
from typing import Optional

from langchain_community.embeddings import HuggingFaceEmbeddings


DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embeddings_model(model_name: Optional[str] = None) -> HuggingFaceEmbeddings:
    """
    Return a cached HuggingFaceEmbeddings instance.
    Uses a small, fast default model if none is provided.
    """
    name = model_name or DEFAULT_EMBEDDING_MODEL
    return HuggingFaceEmbeddings(
        model_name=name,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

