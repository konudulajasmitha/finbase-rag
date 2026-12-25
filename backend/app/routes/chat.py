from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from google import genai
from app.config import GEMINI_API_KEY, LLM_MODEL, TOP_K, MAX_DISTANCE
from app.services.vector_store import FinBaseVectorStore

router = APIRouter(prefix="/api", tags=["chat"])
HISTORY: dict[str, list[dict[str, str]]] = defaultdict(list)

ABSTAIN_MSG = (
    "I couldn't find verified information for that question in the provided FinBase "
    "knowledge base. Please contact FinBase customer support for clarification."
)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    conversation_id: str = "default"
    category: str | None = None


def get_store(request: Request) -> FinBaseVectorStore:
    return request.app.state.store


def build_standalone_query(question: str, history: list[dict[str, str]]) -> str:
    if not history:
        return question
    recent = history[-2:]
    turns = " | ".join(f"Q: {h['q']} A: {h['a']}" for h in recent)
    return f"{turns} -> Current question: {question}"


@router.post("/chat")
def chat(req: ChatRequest, store: FinBaseVectorStore = Depends(get_store)):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    hist = HISTORY[req.conversation_id]
    search_query = build_standalone_query(question, hist)
    hits = store.query(search_query, category=req.category, top_k=TOP_K)

    relevant = [h for h in hits if h["distance"] <= MAX_DISTANCE]
    if not relevant:
        return {"answer": ABSTAIN_MSG, "sources": [], "grounded": False}

    context_blocks = []
    sources = []
    seen_sources = set()
    for h in relevant:
        m = h["metadata"]
        context_blocks.append(f"[{m['source']} | {m['section']} | p.{m['page']}]\n{h['text']}")
        key = (m["source"], m["section"], m["page"])
        if key not in seen_sources:
            seen_sources.add(key)
            sources.append({"document": m["source"], "section": m["section"], "page": m["page"]})

    prompt = (
        "You are FinBase's customer support assistant. Answer using ONLY the retrieved context. "
        "Do not invent rates, fees, dates, or policies. Preserve exact numbers, GST rules, and conditions. "
        "If the context does not answer the question, state that it is unavailable.\n\n"
        f"Context:\n" + "\n\n".join(context_blocks) + f"\n\nQuestion: {question}"
    )

    client = genai.Client(api_key=GEMINI_API_KEY)
    resp = client.models.generate_content(model=LLM_MODEL, contents=prompt)
    answer = (resp.text or ABSTAIN_MSG).strip()

    lower_ans = answer.lower()
    abstained = (not resp.text) or any(
        phrase in lower_ans
        for phrase in (
            "unavailable",
            "not available",
            "not mentioned",
            "not in the provided context",
            "cannot find",
            "couldn't find",
            "do not have information",
        )
    )
    if abstained:
        return {"answer": answer or ABSTAIN_MSG, "sources": [], "grounded": False}

    hist.append({"q": question, "a": answer})
    return {"answer": answer, "sources": sources, "grounded": True}
