
FinBase RAG Support Assistant — Architecture & Verification Notes
System Overview
Frontend (http://localhost:5173): React + Vite chat UI calling VITE_API_BASE (http://127.0.0.1:8000), rendering Grounded / Abstained badges, citation pills, and conversation resets.

Backend (http://localhost:8000): FastAPI service querying ChromaDB with all-MiniLM-L6-v2 embeddings (HF_HOME=D:\hf-cache) and generating responses via gemini-3.5-flash-lite.

Grounding & Abstention Contract
Grounded: Supporting passages exist in retrieved context; displays source metadata pills.

Abstained: Requested info is missing from indexed PDFs; suppresses citation pills.

Operational Notes
GET / returning 404 Not Found on FastAPI is normal if only API routes are mounted.

Unauthenticated Hugging Face Hub warnings are non-blocking unless you hit rate limits.

The Category dropdown currently exposes All.

Verification Checklist
[x] Backend starts on 127.0.0.1:8000

[x] Frontend renders on http://localhost:5173

[x] Grounded query returns citations (sample_2.pdf)

[x] Out-of-scope queries abstain without source pills

[ ] Walkthrough MP4 reviewed for audio and legibility
