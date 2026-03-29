import os
from typing import Any, Dict, Tuple

from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama

from ingest import clone_and_load
from chunking import chunk_documents
from embeddings import get_embeddings_model
from vector_store import build_faiss_index, load_faiss_index


# Allow overriding the model without code changes.
# Example: set OLLAMA_MODEL=phi3:latest
LLM_MODEL_NAME = os.getenv("OLLAMA_MODEL", "phi3:latest")


def get_repo_key_and_retriever(
    repo_url: str,
    force_rebuild: bool = False,
    k: int = 6,
):
    """
    Internal helper that ensures a FAISS index exists and returns (retriever, repo_key).
    """
    embeddings = get_embeddings_model()

    if force_rebuild:
        repo_key, raw_docs = clone_and_load(repo_url, force_reclone=True)
        docs = chunk_documents(raw_docs)
        vs = build_faiss_index(docs, embeddings, repo_key)
        return vs.as_retriever(search_kwargs={"k": k}), repo_key

    # Try to load existing index first
    from ingest import get_repo_paths

    repo_path, repo_key = get_repo_paths(repo_url)
    vs, exists = load_faiss_index(embeddings, repo_key)
    if exists:
        return vs.as_retriever(search_kwargs={"k": k}), repo_key

    # No existing index: clone and build
    repo_key, raw_docs = clone_and_load(repo_url, force_reclone=not repo_path.exists())
    docs = chunk_documents(raw_docs)
    vs = build_faiss_index(docs, embeddings, repo_key)
    return vs.as_retriever(search_kwargs={"k": k}), repo_key


def get_or_create_retriever(
    repo_url: str,
    force_rebuild: bool = False,
    k: int = 6,
):
    return get_repo_key_and_retriever(repo_url, force_rebuild=force_rebuild, k=k)


def _build_qa_chain(retriever, return_source_documents: bool) -> RetrievalQA:
    llm = ChatOllama(
        model=LLM_MODEL_NAME,
        temperature=0.1,
    )

    template = (
        "You are an expert software engineer helping a user understand a GitHub repository.\n"
        "Answer the user's question using the provided context.\n\n"
        "Do not include code blocks in your answer.\n"
        "If the user asks for a specific length (e.g. 'in 10 words'), follow it exactly.\n"
        "Otherwise, keep the answer concise (<= 100 words).\n\n"
        "If relevant, mention file paths (from the `source` metadata) in your answer.\n"
        "If you are unsure or the answer is not present in the context, say so.\n\n"
        "Context:\n{context}\n\n"
        "Question: {question}\n\n"
        "Final answer:\n"
    )

    prompt = PromptTemplate(
        template=template,
        input_variables=["context", "question"],
    )

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=return_source_documents,
    )
    return qa_chain


def answer_question(
    repo_url: str,
    question: str,
    show_code_snippets: bool = False,
) -> Dict[str, Any]:
    """
    High-level entrypoint used by the Streamlit app.
    Ensures the index exists, runs retrieval + QA, and returns both
    the answer and (optionally) the underlying documents.
    """
    k = 6 if show_code_snippets else 3
    retriever, repo_key = get_repo_key_and_retriever(repo_url, force_rebuild=False, k=k)
    qa_chain = _build_qa_chain(retriever, return_source_documents=show_code_snippets)
    result = qa_chain.invoke({"query": question})

    answer = result.get("result", "")
    docs = result.get("source_documents", [])

    return {
        "repo_key": repo_key,
        "answer": answer,
        "documents": docs,
    }

