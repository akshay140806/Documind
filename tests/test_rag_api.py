"""
Integration and Unit Tests for DocuMind AI Enterprise RAG Engine & REST API.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app, seed_sample_knowledge_base
from backend.app.document_parser import DocumentParser
from backend.app.database import db

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_knowledge_base():
    seed_sample_knowledge_base()


def test_health_check_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["documents_indexed"] >= 3


def test_document_parser():
    sample_text = """# Section Alpha
This is alpha content regarding machine calibration.

# Section Beta
This is beta content regarding bearing lubrication."""

    meta, chunks = DocumentParser.parse_document(
        raw_text=sample_text,
        filename="test_manual.md",
        title="Test Manual"
    )

    assert meta.title == "Test Manual"
    assert meta.total_chunks == 2
    assert chunks[0].section_header == "Section Alpha"
    assert chunks[1].section_header == "Section Beta"


def test_query_hybrid_search():
    payload = {
        "query": "What is the acoustic baseline for turbofan inspection?",
        "top_k": 3,
        "search_mode": "hybrid",
        "include_citations": True
    }
    response = client.post("/api/v1/query", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert "answer" in data
    assert len(data["answer"]) > 10
    assert data["confidence_score"] > 0.40
    assert len(data["citations"]) > 0
    assert "turbofan" in data["citations"][0]["doc_title"].lower()


def test_query_robotic_safety():
    payload = {
        "query": "What happens when an operator approaches within 0.75 meters of the robot?",
        "top_k": 2,
        "search_mode": "hybrid",
        "include_citations": True
    }
    response = client.post("/api/v1/query", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert "brakes" in data["answer"].lower() or "locked" in data["answer"].lower()


def test_analytics_endpoint():
    response = client.get("/api/v1/analytics")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert "average_latency_ms" in data
    assert data["total_documents"] >= 3
