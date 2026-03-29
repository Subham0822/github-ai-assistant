import streamlit as st

from rag_pipeline import get_or_create_retriever, answer_question


st.set_page_config(page_title="GitHub Repository AI Assistant", layout="wide")


def main() -> None:
    st.title("GitHub Repository AI Assistant")
    st.write(
        "Ask questions about any public GitHub repository using a local Ollama model "
        "and a FAISS-backed RAG pipeline."
    )

    with st.sidebar:
        st.header("Repository")
        repo_url = st.text_input(
            "GitHub repository URL",
            placeholder="https://github.com/owner/repo",
        )
        reindex = st.checkbox("Force re-index (rebuild FAISS)", value=False)

        build_index = st.button("Ingest & Index Repo")
        st.markdown("---")
        show_snippets = st.checkbox("Show code snippets", value=False)
        max_snippets = st.slider("Max snippets", min_value=1, max_value=10, value=3)

    if build_index:
        if not repo_url:
            st.error("Please enter a GitHub repository URL.")
        else:
            with st.spinner("Cloning repository and building index..."):
                try:
                    retriever, repo_key = get_or_create_retriever(
                        repo_url, force_rebuild=reindex
                    )
                    st.success(f"Index ready for repo key: {repo_key}")
                except Exception as exc:
                    st.error(f"Failed to build index: {exc}")
                    return
    st.markdown("---")

    st.header("Ask a question about the repo")
    question = st.text_area(
        "Your question",
        placeholder="e.g. Where is authentication implemented?",
        height=80,
    )
    ask = st.button("Ask")

    if ask:
        if not repo_url:
            st.error("Please enter a GitHub repository URL (same as indexed).")
            return
        if not question.strip():
            st.error("Please enter a question.")
            return

        with st.spinner("Retrieving context and querying the model..."):
            try:
                result = answer_question(
                    repo_url,
                    question,
                    show_code_snippets=show_snippets,
                )
            except Exception as exc:
                st.error(f"Failed to answer question: {exc}")
                return

        answer_text = result.get("answer", "")
        documents = result.get("documents", [])

        st.subheader("Answer")
        st.write(answer_text)

        if show_snippets and documents:
            st.subheader("Relevant code snippets")
            for idx, doc in enumerate(documents[:max_snippets], start=1):
                metadata = doc.metadata or {}
                source = metadata.get("source", "unknown")
                chunk_id = metadata.get("chunk_id", idx)
                st.markdown(f"**{idx}. {source} (chunk {chunk_id})**")
                st.code(doc.page_content, language="python")


if __name__ == "__main__":
    main()

