"""
Tests for the ALHF Feedback Memory system.
Run with: docker compose exec api pytest tests/ -v
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_feedback_memory_store_and_retrieve():
    """Test that feedback can be stored and retrieved."""
    from app.core.feedback_memory import FeedbackMemory, FeedbackRecord
    from datetime import datetime

    memory = FeedbackMemory(host="chromadb", port=8000)

    # Store a test feedback
    record = FeedbackRecord(
        id="test-001",
        original_question="Does MRI need prior auth?",
        original_answer="Yes",
        feedback_text="Always include CPT codes for imaging",
        feedback_category="accuracy",
        created_at=datetime.utcnow().isoformat(),
    )

    memory.store_feedback(record)

    # Retrieve it
    results = memory.retrieve_relevant_feedback(
        query="What imaging procedures need authorization?",
        top_k=3,
        relevance_threshold=0.1
    )

    assert len(results) > 0, "Should find at least one relevant feedback"
    assert any("CPT" in r["feedback_text"] for r in results), \
        "Should find the CPT feedback"


def test_feedback_stats():
    """Test that stats return correct count."""
    from app.core.feedback_memory import FeedbackMemory

    memory = FeedbackMemory(host="chromadb", port=8000)
    stats = memory.get_stats()

    assert "total_feedback_records" in stats
    assert stats["total_feedback_records"] >= 0


def test_vector_store_search():
    """Test that document search returns results."""
    from app.services.vector_store import VectorStoreService

    vs = VectorStoreService(host="chromadb", port=8000)
    results = vs.search("MRI prior authorization", k=2)

    assert len(results) > 0, "Should find documents about MRI"
    assert any("MRI" in doc.page_content for doc in results), \
        "Results should contain MRI-related content"


def test_document_loader():
    """Test document loading and chunking."""
    from app.services.document_loader import DocumentLoader

    loader = DocumentLoader(chunk_size=800, chunk_overlap=200)
    chunks = loader.load_documents("/app/data/documents")

    assert len(chunks) > 0, "Should load document chunks"
    assert len(chunks) >= 20, "Should have at least 20 chunks from 7 docs"

    # Check metadata
    for chunk in chunks:
        assert "source" in chunk.metadata
        assert "chunk_index" in chunk.metadata


def test_api_health():
    """Test API health endpoint."""
    import requests
    resp = requests.get("http://localhost:8000/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_api_ask_question():
    """Test the QA endpoint."""
    import requests
    resp = requests.post(
        "http://localhost:8000/qa/ask",
        json={"question": "Does MRI need prior auth?"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "answer" in data
    assert "sources" in data
    assert len(data["answer"]) > 50, "Answer should be substantive"