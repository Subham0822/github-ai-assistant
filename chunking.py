from typing import Dict, Any, List

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 200


def chunk_documents(
    raw_docs: List[Dict[str, Any]],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> List[Document]:
    """
    Convert raw documents {\"path\", \"content\"} into LangChain Document chunks
    with overlapping windows and source metadata.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
    )

    documents: List[Document] = []

    for raw in raw_docs:
        path = raw.get("path", "unknown")
        content = raw.get("content", "")
        if not content:
            continue

        chunks = splitter.split_text(content)
        for idx, chunk in enumerate(chunks):
            documents.append(
                Document(
                    page_content=chunk,
                    metadata={
                        "source": path,
                        "chunk_id": idx,
                    },
                )
            )

    return documents

