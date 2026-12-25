import hashlib
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import EMBEDDING_MODEL, VECTOR_DB_PATH
from app.services.document_loader import load_pdfs


class FinBaseVectorStore:
    def __init__(self, persist_dir: str = VECTOR_DB_PATH, model_name: str = EMBEDDING_MODEL):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(
            name="finbase_kb",
            metadata={"hnsw:space": "cosine"},
        )
        self.embedder = SentenceTransformer(model_name)
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=700,
            chunk_overlap=100,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    @staticmethod
    def _file_hash(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def ingest_if_needed(self, data_dir: Path) -> dict:
        indexed_files = 0
        added_chunks = 0
        for pdf_path in sorted(data_dir.glob("*.pdf")):
            file_hash = self._file_hash(pdf_path)
            existing = self.collection.get(where={"source": pdf_path.name}, limit=1)
            if existing["ids"] and existing["metadatas"][0].get("file_hash") == file_hash:
                continue

            if existing["ids"]:
                self.collection.delete(where={"source": pdf_path.name})

            docs = [d for d in load_pdfs(data_dir) if d["metadata"]["source"] == pdf_path.name]
            ids, texts, metadatas = [], [], []
            seen_texts = set()

            for doc in docs:
                for i, chunk in enumerate(self.splitter.split_text(doc["text"])):
                    norm = " ".join(chunk.split()).lower()
                    if norm in seen_texts:
                        continue
                    seen_texts.add(norm)
                    chunk_id = f"{pdf_path.stem}_p{doc['metadata']['page']}_c{i}_{file_hash[:8]}"
                    ids.append(chunk_id)
                    texts.append(chunk)
                    metadatas.append({**doc["metadata"], "file_hash": file_hash})

            if texts:
                vectors = self.embedder.encode(texts, normalize_embeddings=True).tolist()
                self.collection.add(ids=ids, documents=texts, embeddings=vectors, metadatas=metadatas)
                indexed_files += 1
                added_chunks += len(texts)

        return {"indexed_files": indexed_files, "added_chunks": added_chunks, "total_chunks": self.collection.count()}

    def query(self, question: str, category: str | None = None, top_k: int = 4) -> list[dict]:
        q_vec = self.embedder.encode([question], normalize_embeddings=True).tolist()
        where = {"category": category} if category else None
        res = self.collection.query(
            query_embeddings=q_vec,
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        hits = []
        for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
            hits.append({"text": doc, "metadata": meta, "distance": float(dist)})
        return hits
