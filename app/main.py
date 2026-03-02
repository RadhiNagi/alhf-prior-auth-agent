"""
ALHF Prior-Auth Knowledge Agent — Main Application
=====================================================
Connects all components: RAG pipeline, feedback memory, API routes.

Services initialized:
- VectorStoreService → connects to ChromaDB
- FeedbackMemory → stores/retrieves expert feedback
- ALHFPipeline → orchestrates the full Q&A flow
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.services.vector_store import VectorStoreService
from app.core.feedback_memory import FeedbackMemory
from app.core.rag_pipeline import ALHFPipeline

# ---- Global instances (like Singleton in Project B) ----
_vector_store = None
_feedback_memory = None
_pipeline = None


def get_vector_store() -> VectorStoreService:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStoreService(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
    return _vector_store


def get_feedback_memory() -> FeedbackMemory:
    global _feedback_memory
    if _feedback_memory is None:
        _feedback_memory = FeedbackMemory(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
    return _feedback_memory


def get_pipeline() -> ALHFPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = ALHFPipeline(
            feedback_memory=get_feedback_memory(),
            vector_store=get_vector_store(),
        )
    return _pipeline


# ---- Application startup ----
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup."""
    print("Starting ALHF Prior-Auth Knowledge Agent...")
    # Pre-initialize connections
    vs = get_vector_store()
    stats = vs.get_collection_stats()
    print(f"  Vector store: {stats['total_documents']} document chunks loaded")

    fm = get_feedback_memory()
    fb_stats = fm.get_stats()
    print(f"  Feedback memory: {fb_stats['total_feedback_records']} feedback records")

    _ = get_pipeline()
    print("  ALHF Pipeline: ready")
    print("Agent is ready!")
    yield
    print("Shutting down ALHF agent...")


# ---- Create FastAPI app ----
app = FastAPI(
    title="ALHF Prior-Auth Knowledge Agent",
    description="AI agent that learns from expert feedback for healthcare prior authorization",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Register API routes ----
from app.api.routes_qa import router as qa_router
from app.api.routes_feedback import router as feedback_router

app.include_router(qa_router)
app.include_router(feedback_router)


@app.get("/", tags=["Health"])
async def root():
    return {"message": "ALHF Prior-Auth Agent is running", "status": "healthy"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}


@app.get("/stats", tags=["Health"])
async def system_stats():
    """Get full system statistics."""
    vs = get_vector_store()
    fm = get_feedback_memory()
    return {
        "documents": vs.get_collection_stats(),
        "feedback": fm.get_stats(),
    }