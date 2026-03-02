"""
Pydantic models — define the SHAPE of data going in and out of the API.

Same concept as Project B:
Think of these as MEDICAL FORMS — they ensure data has the right fields.
"""
from pydantic import BaseModel
from typing import List, Optional


# ---- Question/Answer ----

class QuestionInput(BaseModel):
    """What the user sends when asking a question."""
    question: str

    model_config = {"json_schema_extra": {
        "examples": [{"question": "Does MRI need prior authorization?"}]
    }}


class AnswerResponse(BaseModel):
    """What the API returns after answering."""
    answer: str
    original_query: str
    rewritten_query: str
    query_was_rewritten: bool
    total_feedback_found: int
    retrieval_feedback_used: int
    response_feedback_used: int
    feedback_applied: List[str]
    feedback_count: int
    sources: List[str]


# ---- Feedback ----

class FeedbackInput(BaseModel):
    """What the expert sends when giving feedback."""
    question: str       # The question that was asked
    answer: str         # The answer that was given
    feedback_text: str  # Expert correction in natural language
    category: str       # "accuracy" | "response_style" | "retrieval" | "scope"

    model_config = {"json_schema_extra": {
        "examples": [{
            "question": "Does MRI need prior auth?",
            "answer": "Yes, MRI needs prior auth.",
            "feedback_text": "Always include the CPT code range (70551-70559) when discussing MRI authorization",
            "category": "accuracy"
        }]
    }}


class FeedbackResponse(BaseModel):
    """What the API returns after storing feedback."""
    id: str
    message: str
    total_feedback_count: int


# ---- Stats ----

class StatsResponse(BaseModel):
    """System statistics."""
    total_documents: int
    total_feedback_records: int