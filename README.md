# GitHub Repository AI Assistant (Local, Free RAG)

[![CI](https://github.com/YOUR_USERNAME/github-ai-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/github-ai-assistant/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

This project is a fully local, free **GitHub Repository AI Assistant**.  
You paste a GitHub repo URL, and the app lets you ask natural-language questions such as:

- Where is authentication implemented?
- How does the main data pipeline work?
- What is the architecture of this repo?

Under the hood it uses:

- **Python** for all backend logic
- **Ollama** with a local model (default: `phi3:latest`) as the LLM
- **sentence-transformers** embeddings
- **FAISS** as the vector database
- **LangChain** for RAG orchestration
- **Streamlit** as the UI

---

## Project structure

```text
github-ai-assistant/
├── app.py             # Streamlit UI
├── ingest.py          # Clone repo + load files
├── chunking.py        # Split code/docs into chunks
├── embeddings.py      # Embedding model (sentence-transformers)
├── vector_store.py    # FAISS index build/load
├── rag_pipeline.py    # Retrieval + LLM reasoning
│
├── utils/
│   ├── file_loader.py # Safe file reading + traversal
│   └── cleaner.py     # Ignore lists, filters, size checks
│
├── repo/              # Cloned GitHub repositories (ignored by git)
├── data/
│   └── faiss_index/   # Saved FAISS indices per repo
│
├── requirements.txt   # Python dependencies
├── README.md          # This file
├── LICENSE            # MIT
└── .gitignore
```

After you create the GitHub repository, replace `YOUR_USERNAME` in the CI badge URL at the top of this file (and in the link target) so the badge matches your account and repo name.

---

## How it works (high level)

1. **Ingest** (`ingest.py`)
   - Clones the target GitHub repo into `repo/<owner_repo>/`.
   - Walks the repo and collects text from relevant files (`.py`, `.js`, `.ts`, `.tsx`, `.md`, etc.).
   - Skips large/binary/irrelevant folders like `.git`, `node_modules`, `dist`, `__pycache__`, etc.

2. **Chunking** (`chunking.py`)
   - Splits each file into overlapping text chunks using LangChain's `RecursiveCharacterTextSplitter`.
   - Preserves metadata such as file path and chunk index so we can later show where each answer came from.

3. **Embeddings** (`embeddings.py`)
   - Uses a sentence-transformers model (`sentence-transformers/all-MiniLM-L6-v2` by default) to embed each chunk into a vector.

4. **Vector store** (`vector_store.py`)
   - Stores embeddings in a FAISS index using LangChain's `FAISS` wrapper.
   - Indexes are saved under `data/faiss_index/<repo_key>` so you can reuse them across runs.

5. **RAG pipeline** (`rag_pipeline.py`)
   - Given a repo URL, ensures the FAISS index exists (builds it if needed).
   - Builds a retriever over the index.
   - Uses an Ollama-backed LLM (`phi3:mini` by default) via LangChain to answer questions using retrieved context.
   - Returns both the final answer and the source documents used, so the UI can show file paths and code snippets.

6. **UI** (`app.py`)
   - Streamlit app where you:
     - Enter a GitHub URL
     - Optionally force re-indexing
     - Ask questions about the repo
   - Displays:
     - The answer
     - List of relevant file paths
     - Expandable code snippets for each retrieved chunk

---

## Requirements

- **Python** 3.11 or newer (3.11 and 3.12 are tested in CI)
- **Git** on your `PATH` (for cloning repositories)
- **Ollama** with a pulled model (see below)

---

## Setup

### 1. Install Python and create a virtual environment

```bash
cd github-ai-assistant
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Install and configure Ollama

1. Install Ollama from the official site: `https://ollama.com/`
2. Start the Ollama service (usually automatic after install).
3. Pull a model. The app defaults to `phi3:latest` (see `LLM_MODEL_NAME` in `rag_pipeline.py`). Example:

```bash
ollama pull phi3:latest
```

You can use another model by setting the environment variable `OLLAMA_MODEL` (for example `export OLLAMA_MODEL=llama3:8b` on Linux/macOS, or `$env:OLLAMA_MODEL="llama3:8b"` in PowerShell) before starting the app, or by editing `LLM_MODEL_NAME` in `rag_pipeline.py`.

---

## Running the app

From the project root:

```bash
streamlit run app.py
```

Then open the URL shown in the terminal (typically `http://localhost:8501`) in your browser.

### Typical usage flow

1. Paste a GitHub repo URL (e.g. `https://github.com/langchain-ai/langchain`).
2. Click **“Ingest & Index Repo”**:
   - The app clones the repo under `repo/`.
   - It loads relevant files, chunks them, embeds them, and builds a FAISS index under `data/faiss_index/<owner_repo>/`.
3. Ask a question (e.g. “Where is authentication implemented?”).
4. The assistant:
   - Retrieves the most relevant chunks from FAISS.
   - Calls the Ollama LLM with the context.
   - Shows a concise answer plus the underlying file paths and snippets.

If you update the repo or want to rebuild the index, enable **“Force re-index”** before clicking **“Ingest & Index Repo”**.

---

## Implementation details

- **Multiple repositories**
  - Each repo URL is converted into a *repo key* like `owner_repo`.
  - Clones live under `repo/<repo_key>/`.
  - FAISS indices live under `data/faiss_index/<repo_key>/`.
  - This means you can index multiple repos; each gets its own cached index.

- **File paths in answers**
  - Every chunk carries `metadata["source"] = "<relative/path/to/file>"`.
  - The prompt encourages the LLM to reference these paths.
  - The UI explicitly shows file paths next to snippets.

- **Performance considerations**
  - Only specific extensions are loaded; large/binary files are skipped.
  - Large files are filtered by size via `utils/cleaner.py`.
  - FAISS indices are cached and reused, so you do not recompute embeddings every run.

---

## Troubleshooting

- **Ollama not running**
  - Error will mention connection issues to Ollama.
  - Ensure the Ollama service is running and that you can run `ollama list` from your terminal.

- **Git not installed**
  - Cloning will fail if `git` is missing.
  - Install Git and ensure it is available on your `PATH`.

- **No supported files found**
  - Some tiny or very binary-heavy repos might not have any `.py/.js/.ts/.md` files.
  - Adjust allowed extensions in `utils/cleaner.py` if needed.

---

## Resume-ready improvement ideas

If you want to extend this project and showcase it on your resume:

- **Better UI/UX**
  - Add a history of questions and answers.
  - Show a tree view of the repo with highlighted files touched by recent queries.

- **Smarter retrieval**
  - Add hybrid search (keyword + vector).
  - Use different chunking strategies for code vs. docs.

- **Advanced features**
  - Let users select from previously indexed repos via a dropdown.
  - Support repo branches/tags.
  - Add a CLI entrypoint for batch Q&A or offline summarization.

- **Quality improvements**
  - Add unit tests for chunking, ingestion, and retrieval logic.
  - Add configurable settings (chunk size, overlap, top-k) via a simple config file or Streamlit sidebar controls.

This project already demonstrates a **production-like RAG architecture** on top of GitHub repos using **fully local, free tooling**—great material for a portfolio or resume.

---

## License

This project is released under the [MIT License](LICENSE).

---

## First push to GitHub

If this folder is not yet a remote repository:

```bash
git init
git add .
git commit -m "Initial commit: local RAG assistant for GitHub repos"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/github-ai-assistant.git
git push -u origin main
```

Replace `YOUR_USERNAME` and the repository name with your own. Ensure `repo/` and `data/` stay untracked (they are listed in `.gitignore`).

