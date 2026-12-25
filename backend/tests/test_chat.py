from fastapi.testclient import TestClient
from app.routes import chat as chat_routes
from main import app


class DummyStore:
    def __init__(self, hits):
        self._hits = hits
        self.collection = type("Col", (), {"count": lambda self: len(hits)})()

    def query(self, question, category=None, top_k=4):
        return self._hits


def test_empty_question_returns_400():
    app.state.store = DummyStore([])
    app.state.ingest_stats = {"total_chunks": 0}
    client = TestClient(app)
    res = client.post("/api/chat", json={"question": "   "})
    assert res.status_code == 400


def test_abstains_when_no_relevant_hits():
    app.state.store = DummyStore([])
    app.state.ingest_stats = {"total_chunks": 0}
    client = TestClient(app)
    res = client.post("/api/chat", json={"question": "What is FinBase home loan rate?"})
    assert res.status_code == 200
    data = res.json()
    assert data["grounded"] is False
    assert data["sources"] == []


def test_grounded_response_with_citations(monkeypatch):
    hits = [{
        "text": "UPI disputes are typically resolved within T+2 working days.",
        "metadata": {"source": "sample_2.pdf", "page": 3, "category": "payments_upi", "section": "Disputes"},
        "distance": 0.2,
    }]
    app.state.store = DummyStore(hits)
    app.state.ingest_stats = {"total_chunks": 1}

    class FakeResponse:
        text = "UPI disputes are typically resolved within T+2 working days."

    class FakeModels:
        def generate_content(self, model, contents):
            return FakeResponse()

    class FakeClient:
        def __init__(self, api_key=None):
            self.models = FakeModels()

    monkeypatch.setattr(chat_routes.genai, "Client", FakeClient)
    client = TestClient(app)
    res = client.post("/api/chat", json={"question": "UPI dispute timeline?"})
    assert res.status_code == 200
    data = res.json()
    assert data["grounded"] is True
    assert data["sources"][0]["document"] == "sample_2.pdf"
