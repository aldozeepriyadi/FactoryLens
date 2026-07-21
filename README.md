# FactoryLens

**FactoryLens** is a portfolio-ready industrial maintenance investigation workspace. It combines a responsive React operations dashboard with a FastAPI backend, SQLite persistence, multimodal evidence ingestion, LangChain chunking, Gemini embeddings, FAISS retrieval, and traceable source citations.

The interface is designed as an industrial operations product—not a generic AI chat screen. Investigation is presented as a recorded engineering workflow alongside assets, evidence, sensor trends, and source traceability.

## Current RAG stack

```python
from langchain_text_splitters import CharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document
from faiss import IndexFlatL2
from langchain_community.docstore.in_memory import InMemoryDocstore
from langchain_community.vectorstores import FAISS
```

Pipeline:

```text
PDF / CSV / text / image / audio
        ↓
Text extraction, image description, or audio transcription
        ↓
LangChain Document + CharacterTextSplitter
        ↓
GoogleGenerativeAIEmbeddings or local hash embeddings
        ↓
Embedding BLOB + chunk metadata in SQLite
        ↓
IndexFlatL2 + LangChain FAISS retrieval
        ↓
Gemini grounded response with citations
```

Image and audio evidence are first converted into grounded text by Gemini, then indexed using the LangChain text embedding interface.

## Chat memory

Every user and assistant message is persisted in the SQLite table `conversation_messages`. The incident workspace reloads this history after a refresh. Before retrieval, recent messages are used to rewrite follow-up questions into standalone search queries; the same recent history is also passed to Gemini when producing the next grounded response.

This supports follow-ups such as:

```text
User: Apa dua kemungkinan penyebab utama?
User: Yang pertama didukung oleh dokumen mana?
```

## Included technology

- React + TypeScript + Vite 6, compatible with Node.js 20.11
- Material UI responsive industrial interface
- TanStack Query server-state management
- Recharts sensor timeline
- FastAPI REST backend
- SQLAlchemy + SQLite
- LangChain `CharacterTextSplitter`
- Gemini `GoogleGenerativeAIEmbeddings`
- FAISS `IndexFlatL2`
- PDF, CSV, text, image, and audio ingestion
- Page, CSV-row, image-analysis, and audio-transcript citations
- Persistent incident-specific chat memory

## Prerequisites

- Miniconda or Python 3.11+
- Node.js 20.11.0 or newer Node 20 release
- npm
- Gemini API key (optional; recommended for answer synthesis and image/audio understanding)

Without a Gemini key, FactoryLens uses deterministic 512-dimensional local embeddings for text, PDF, and CSV retrieval. Configure Gemini for richer grounded answer synthesis and image/audio understanding.

## 1. Backend with Miniconda

Open Anaconda Prompt or PowerShell with Conda available:

```powershell
conda create -n factorylens python=3.11 -y
conda activate factorylens
cd D:\factorylens-fullstack\factorylens\backend
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `faiss-cpu` cannot be installed by pip on Windows, install it through Conda and repeat the requirements installation:

```powershell
conda install -c conda-forge faiss-cpu -y
pip install -r requirements.txt
```

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Edit `backend/.env`:

```env
GEMINI_API_KEY=your_key_here
GEMINI_CHAT_MODEL=gemini-3.5-flash
GEMINI_EMBEDDING_MODEL=gemini-embedding-2
GEMINI_EMBEDDING_DIMENSION=768
ALLOW_LOCAL_EMBEDDING_FALLBACK=true
LOCAL_EMBEDDING_DIMENSION=512
CHAT_HISTORY_MESSAGES=10
```

### Important upgrade step

Older FactoryLens releases stored 384-dimensional vectors. This version can re-index automatically on the first investigation request, or you can rebuild the demo database explicitly:

```powershell
python -m app.seed --reset
```

Start the API:

```powershell
uvicorn app.main:app --reload --port 8000
```

Open:

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`

## 2. Frontend

Open a second terminal:

```powershell
cd D:\factorylens-fullstack\factorylens\frontend
node --version
npm config set registry https://registry.npmjs.org/
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## 3. Verify persistence

Open **Incidents → INC-2026-0042**, ask two related questions, refresh the page, and confirm both messages remain visible.

You can also inspect SQLite directly from the backend directory:

```powershell
python -c "import sqlite3; db=sqlite3.connect('factorylens.db'); print(db.execute('SELECT role, content, created_at FROM conversation_messages ORDER BY id').fetchall())"
```

## Relevant RAG documents

From the repository root:

```powershell
python scripts/download_reference_docs.py
```

Then reset the seed so those documents are embedded:

```powershell
cd backend
python -m app.seed --reset
```

## Safety boundary

FactoryLens is an investigation-support prototype. It does not replace OEM manuals, approved lockout/tagout programs, qualified maintenance personnel, or formal root-cause analysis. Generated hypotheses must be verified against original evidence and site procedures.

## Troubleshooting: `422 No processed evidence is available`

This project now has an offline embedding fallback. When `GEMINI_API_KEY` is blank, PDF, CSV, Markdown, log, JSON, and text evidence can still be chunked, embedded locally, and retrieved through FAISS. Gemini remains optional for richer answer synthesis and image/audio interpretation.

After updating an older project copy, restart the backend. The first investigation request automatically re-indexes evidence whose vectors were created with another embedding dimension. To rebuild everything explicitly:

```powershell
cd backend
python -m app.seed --reset
```

Check the evidence table before investigating. A failed evidence row now displays its processing error directly. The API also returns actionable status codes:

- `409`: no evidence is attached to the incident or its asset.
- `422`: evidence exists but could not be converted into searchable chunks.
- `503`: the active embedding configuration could not initialize or re-index.
