# FinBase RAG Support Assistant

Grounded financial support assistant built with FastAPI, ChromaDB (`all-MiniLM-L6-v2`), `gemini-3.5-flash-lite`, and a React (Vite) frontend.

## Prerequisites & Offloaded Paths
- Python 3.11 venv at `D:\finbase-venv\.venv`
- HuggingFace cache at `D:\hf-cache`
- `backend/.env` with `GEMINI_API_KEY` and `LLM_MODEL=gemini-3.5-flash-lite`
- `frontend/.env.local` with `VITE_API_BASE=http://127.0.0.1:8000`

## Run Backend
```powershell
cd C:\Users\DELL\finbase-rag\backend
D:\finbase-venv\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "."
$env:HF_HOME = "D:\hf-cache"
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
Run Frontend
PowerShell
cd C:\Users\DELL\finbase-rag\frontend
npm install
npm run dev
