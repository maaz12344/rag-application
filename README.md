# DocuMind RAG

A full-stack Retrieval-Augmented Generation (RAG) application for uploading documents (`.pdf`, `.docx`, `.txt`) and asking grounded questions powered by local **Ollama**, **ChromaDB**, **FastAPI**, and **Next.js**.

## Features

- **Document Ingestion**: Upload `.pdf`, `.docx`, and `.txt` files (up to 10 MB), extract text, split into overlapping chunks, generate embeddings with `sentence-transformers/all-MiniLM-L6-v2`, and store them in ChromaDB.
- **Grounded Q&A**: Retrieves the top-$k$ most relevant chunks and generates answers strictly from the supplied context using a local Ollama model (`qwen3:4b` by default).
- **Source Citations**: Every answer returns the retrieved source chunks, filenames, chunk indices, and similarity distances.
- **Knowledge Base Management**: List indexed documents and delete documents (removing both their vector chunks and uploaded files).
- **Modern Web UI**: Next.js + Tailwind CSS interface with drag-and-drop uploads, document management sidebar, and collapsible source citations.

## Tech Stack

- **Backend**: FastAPI, Uvicorn, Pydantic v2, PyMuPDF (`pymupdf`), `python-docx`, `sentence-transformers`, ChromaDB, Ollama Python SDK
- **Frontend**: Next.js 16, React 19, TypeScript, Tailwind CSS v4
- **Vector Store**: ChromaDB (persistent local storage in `chroma_db/`)
- **LLM**: Local Ollama (`qwen3:4b` or `llama3.2`)

## Project Structure

```text
rag-application/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # Document & chat API endpoints
│   │   ├── core/             # Settings & environment configuration
│   │   ├── embeddings/       # SentenceTransformer embedding model
│   │   ├── generation/       # Ollama LLM answer generation
│   │   ├── ingestion/        # PDF/DOCX/TXT loaders & text splitter
│   │   ├── retrieval/        # Semantic similarity retriever
│   │   ├── schemas/          # Pydantic request/response models
│   │   ├── services/         # End-to-end RAG ingestion & Q&A service
│   │   ├── vectorstore/      # ChromaDB client & collection helpers
│   │   └── main.py           # FastAPI app entrypoint
│   ├── tests/                # Pytest suite
│   └── requirements.txt
├── frontend/
│   ├── app/                  # Next.js App Router pages & layout
│   └── package.json
├── .env.example
└── README.md
```

## Prerequisites

- **Python** 3.11+
- **Node.js** 20+
- **Ollama** installed and running locally (`http://localhost:11434`) with a pulled model:
  ```powershell
  ollama pull qwen3:4b
  ```

## Setup & Running Locally

### 1. Environment Configuration

Create a `.env` file in the project root (or copy `.env.example`):

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen3:4b
OLLAMA_BASE_URL=http://localhost:11434
```

### 2. Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000` (interactive docs at `http://localhost:8000/docs`).

### 3. Frontend Setup

In a separate terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000` in your browser.

> Optional: Set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` if the backend runs on a different host/port (defaults to `http://localhost:8000`).

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check |
| `GET` | `/api/documents` | List indexed documents and chunk counts |
| `POST` | `/api/documents/upload` | Upload and index a `.pdf`, `.docx`, or `.txt` file |
| `DELETE` | `/api/documents/{document_id}` | Delete a document and its indexed chunks |
| `POST` | `/api/chat` | Ask a question and receive an answer with source chunks |

## Running Tests

From the project root:

```powershell
$env:PYTHONPATH="backend"
.\backend\venv\Scripts\python.exe -m pytest backend\tests -v
```
