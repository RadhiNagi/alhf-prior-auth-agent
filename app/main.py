"""
ALHF Prior-Auth Knowledge Agent
================================
A RAG-based QA agent that learns from natural language feedback
using the ALHF (Agent Learning from Human Feedback) paradigm.

Healthcare domain: Prior Authorization for insurance claims.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="ALHF Prior-Auth Knowledge Agent",
    description="AI agent that learns from expert feedback for healthcare prior authorization",
    version="1.0.0"
)

# Allow Streamlit dashboard to talk to API (same CORS as Project B)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "ALHF Prior-Auth Agent is running", "status": "healthy"}

@app.get("/health")
async def health():
    return {"status": "ok"}