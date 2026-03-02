"""
Feedback API Routes
=====================
These endpoints let experts TEACH the agent.

This is the ALHF learning mechanism:
  POST /feedback/      → Submit feedback (the agent learns!)
  GET  /feedback/      → View all feedback
  GET  /feedback/stats → Get statistics
"""
from fastapi import APIRouter
from datetime import datetime
import uuid

from app.models.schemas import FeedbackInput, FeedbackResponse

router = APIRouter(prefix="/feedback", tags=["Expert Feedback (ALHF)"])


@router.post("/", response_model=FeedbackResponse)
async def submit_feedback(input: FeedbackInput):
    """
    Submit expert feedback on a response.

    THIS IS THE ALHF LEARNING MECHANISM.
    The feedback is stored as a vector embedding and will be
    automatically applied to future similar questions.

    Categories:
    - "accuracy": factual corrections → changes response content
    - "response_style": formatting/presentation → changes response style
    - "retrieval": search improvements → changes which documents are found
    - "scope": topic boundaries → changes query scope
    """
    from app.main import get_feedback_memory
    from app.core.feedback_memory import FeedbackRecord

    memory = get_feedback_memory()

    record = FeedbackRecord(
        id=str(uuid.uuid4()),
        original_question=input.question,
        original_answer=input.answer,
        feedback_text=input.feedback_text,
        feedback_category=input.category,
        created_at=datetime.utcnow().isoformat(),
    )

    memory.store_feedback(record)
    stats = memory.get_stats()

    return FeedbackResponse(
        id=record.id,
        message="Feedback stored. Agent will apply this to future similar questions.",
        total_feedback_count=stats["total_feedback_records"],
    )


@router.get("/")
async def list_feedback():
    """View all stored expert feedback."""
    from app.main import get_feedback_memory
    memory = get_feedback_memory()
    return {
        "feedback": memory.get_all_feedback(),
        "stats": memory.get_stats(),
    }


@router.get("/stats")
async def get_stats():
    """Get feedback statistics."""
    from app.main import get_feedback_memory
    return get_feedback_memory().get_stats()