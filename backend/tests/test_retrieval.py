from fastapi.testclient import TestClient

from app.main import app
from app.services import rag_service


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat_endpoint_returns_answer_and_sources(monkeypatch):
    def fake_retrieve_documents(query: str, top_k: int | None = None):
        return [
            {
                "content": "AI enables machines to perform human-like tasks.",
                "metadata": {
                    "document_id": "doc-1",
                    "filename": "ai.txt",
                    "chunk_index": 0,
                },
                "distance": 0.12,
            }
        ]

    def fake_generate_answer(question: str, context: str) -> str:
        assert "AI enables machines" in context
        return "AI enables machines to perform tasks requiring human intelligence."

    monkeypatch.setattr(rag_service, "retrieve_documents", fake_retrieve_documents)
    monkeypatch.setattr(rag_service, "generate_answer", fake_generate_answer)

    response = client.post(
        "/api/chat",
        json={"question": "What is Artificial Intelligence?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "human intelligence" in body["answer"]
    assert len(body["sources"]) == 1
    assert body["sources"][0]["filename"] == "ai.txt"


def test_chat_endpoint_empty_question():
    response = client.post("/api/chat", json={"question": ""})
    assert response.status_code == 422
