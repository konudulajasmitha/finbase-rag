# FinBase RAG Support Assistant

A grounded financial support assistant with explicit **Grounded** and **Abstained** states, source citation pills, and a React (Vite) chat UI backed by FastAPI, ChromaDB (`all-MiniLM-L6-v2`), and `gemini-3.5-flash-lite`.

## Key Features
- **Grounded RAG Responses:** Retrieves relevant financial PDF chunks from ChromaDB and renders citation pills (document name, question/case reference, and page number).
- **Explicit Abstention:** Refuses to speculate when information is missing from the retrieved context, rendering an **Abstained** state with no source pills.
- **Session Controls:** Includes a **Category** selector (currently `All` in the UI) and **New chat** reset.
- **Offloaded Local Setup:** Keeps the Python virtual environment and Hugging Face cache on `D:` while keeping the repository clean.

## Project Structure
```text
finbase-rag/
├── backend/          # FastAPI app, RAG pipeline, ChromaDB retrieval, grounding/abstention logic
├── data/             # Source financial PDFs (e.g., sample_2.pdf)
├── frontend/         # React + Vite chat UI
│   └── src/
├── ARCHITECTURE.md
└── README.md
Prerequisites & Environment Paths
Python venv: D:\finbase-venv\.venv (Python 3.11)

Hugging Face cache: D:\hf-cache

Backend env (backend/.env): GEMINI_API_KEY, LLM_MODEL=gemini-3.5-flash-lite

Frontend env (frontend/.env.local): VITE_API_BASE=http://127.0.0.1:8000

Running Locally
1. Start the Backend (FastAPI / Uvicorn)
PowerShell
cd C:\Users\DELL\finbase-rag\backend
D:\finbase-venv\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "."
$env:HF_HOME = "D:\hf-cache"
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
2. Start the Frontend (Vite)
PowerShell
cd C:\Users\DELL\finbase-rag\frontend
npm install
npm run dev
Open http://localhost:5173 in your browser.

Troubleshooting: Stale Port 5173 or vite:command-lock
PowerShell
Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty OwningProcess -Unique |
  ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }
Remove-Item "C:\Users\DELL\finbase-rag\frontend\node_modules\.vite\*.lock" -Force -ErrorAction SilentlyContinue

cd C:\Users\DELL\finbase-rag\frontend
npx vite --bypass-lock
Demo Prompts & Expected Behavior
Grounded query: What is the UPI dispute resolution timeline? -> Grounded badge + sample_2.pdf citations.

Abstention query #1: What are the personal loan tenure options? -> Abstained badge, no source pills.

Abstention query #2: What is FinBase home loan interest rate? -> Abstained badge, no source pills.

Reset: Click New chat to clear the conversation.
