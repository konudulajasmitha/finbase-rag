from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.config import DATA_DIR, FRONTEND_URL, VECTOR_DB_PATH, EMBEDDING_MODEL
from app.routes import chat as chat_routes
from app.services.vector_store import FinBaseVectorStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    store = FinBaseVectorStore(persist_dir=VECTOR_DB_PATH, model_name=EMBEDDING_MODEL)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    stats = store.ingest_if_needed(DATA_DIR)
    app.state.store = store
    app.state.ingest_stats = stats
    yield


app = FastAPI(title="FinBase RAG API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health(request: Request):
    store: FinBaseVectorStore = request.app.state.store
    return {
        "status": "ok",
        "chunks": store.collection.count(),
        "ingest_stats": request.app.state.ingest_stats,
    }


@app.post("/api/chat")
def chat_endpoint(req: chat_routes.ChatRequest, request: Request):
    return chat_routes.chat(req, request.app.state.store)
