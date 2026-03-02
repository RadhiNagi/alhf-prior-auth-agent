"""
Question-Answer API Routes
============================
These endpoints let users ASK QUESTIONS to the ALHF agent.

Endpoints:
  POST /qa/ask  → Ask a question, get an answer with feedback applied
"""
from fastapi import APIRouter
from app.models.schemas import QuestionInput, AnswerResponse

router = APIRouter(prefix="/qa", tags=["Question & Answer"])


@router.post("/ask", response_model=AnswerResponse)
async def ask_question(input: QuestionInput):
    """
    Ask a question to the ALHF Prior-Auth Knowledge Agent.

    The agent will:
    1. Check for relevant expert feedback
    2. Rewrite the search query if feedback suggests it
    3. Search the knowledge base
    4. Generate an answer following feedback rules
    """
    from app.main import get_pipeline

    pipeline = get_pipeline()
    result = pipeline.answer(input.question)

    return AnswerResponse(**result)