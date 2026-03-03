# 🧠 ALHF Prior-Auth Knowledge Agent

## Screenshots

### Swagger - Ask Question
![Swagger QA](docs/screenshots/swagger_qa.png)

### Swagger - Expert Feedback
![Swagger Feedback](docs/screenshots/swagger_feedback.png)

### Streamlit Dashboard
![Dashboard](docs/screenshots/streamlit_dashboard.png)

### Evaluation Results when Threshold = 0.3
![Evaluation](docs/screenshots/evaluation_results.png)

### Evaluation Results when Threshold = 0.6
![Evaluation](docs/screenshots/evaluation_results1.png)

A **RAG-based healthcare QA agent** that learns from natural language feedback using the **ALHF (Agent Learning from Human Feedback)** paradigm from Databricks research.

## What Makes This Special

Traditional RAG agents answer questions but **never improve**. This agent:

1. **Answers** questions using healthcare prior-authorization documents
2. **Learns** from expert feedback in plain English (e.g., "Always include CPT codes")
3. **Applies** past feedback to ALL future similar questions automatically
4. **Improves** measurably — quality scores increase with each feedback record

This implements the two core ALHF challenges:
- **Scoping**: Semantic similarity determines when past feedback applies to new questions
- **Assignment**: Feedback is routed to the right pipeline component (query rewriter vs. response generator)

## Architecture
```
┌─────────────────────────────────────────────────┐
│              Docker Compose Stack                │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │ FastAPI   │  │ ChromaDB │  │  Streamlit   │  │
│  │ Backend   │  │ Vector   │  │  Dashboard   │  │
│  │ :8000     │  │ Store    │  │  :8501       │  │
│  └────┬──────┘  └────┬─────┘  └──────┬───────┘  │
│       └──────────────┼───────────────┘           │
│              ┌───────┴────────┐                  │
│              │  PostgreSQL    │                  │
│              │  :5432         │                  │
│              └────────────────┘                  │
└─────────────────────────────────────────────────┘
```

## Quick Start
```bash
# Clone
git clone https://github.com/RadhiNagi/alhf-prior-auth-agent.git
cd alhf-prior-auth-agent

# Configure
cp .env.example .env
# Add your OPENAI_API_KEY to .env

# Run
docker compose up --build -d

# Load knowledge base
docker compose exec api python scripts/create_prior_auth_docs.py
docker compose exec api python scripts/load_documents.py

# Access
# API Docs: http://localhost:8000/docs
# Dashboard: http://localhost:8501
```

## Key Metrics

| Metric | Value |
|--------|-------|
| Knowledge base | 7 healthcare documents, 25 chunks |
| Feedback learning | Measurable improvement with 4 feedback records |
| Docker services | 4 (FastAPI, ChromaDB, PostgreSQL, Streamlit) |
| API endpoints | 6 (QA, Feedback CRUD, Health, Stats) |
| Test coverage | Document loading, vector search, feedback memory, API |

## Technology Stack

- **Backend**: Python 3.11, FastAPI, LangChain
- **Vector DB**: ChromaDB (cosine similarity search)
- **LLM**: OpenAI GPT-4o-mini (embeddings + generation)
- **Database**: PostgreSQL 16
- **Frontend**: Streamlit
- **Infrastructure**: Docker Compose (4 services)
- **Testing**: pytest

## ALHF Pipeline Flow
```
User Question
     ↓
┌─── ALHF Pipeline ─────────────────────────┐
│ 1. Retrieve relevant feedback (SCOPING)    │
│ 2. Split feedback by category (ASSIGNMENT) │
│    → retrieval feedback → Query Rewriter   │
│    → accuracy feedback → Response Gen      │
│ 3. Rewrite search query                   │
│ 4. Search ChromaDB for documents          │
│ 5. Generate answer with feedback rules    │
└────────────────────────────────────────────┘
     ↓
Answer (with feedback applied)
```

## Healthcare Knowledge Base

- Prior Authorization Policy Overview
- Imaging Services Requirements (MRI, CT, PET)
- Surgical Services Requirements (bariatric, spinal, joint)
- Medication Requirements (biologics, step therapy)
- DME Requirements (wheelchair, CPAP, prosthetics)
- Appeals and Denials Process
- FHIR/Da Vinci Implementation Guide

## Running Tests
```bash
docker compose exec api pytest tests/ -v
```

## Evaluation
```bash
python scripts/evaluate.py
```

## Inspired By

- [Databricks ALHF Blog](https://www.databricks.com/blog/agent-learning-human-feedback-alhf-databricks-knowledge-assistant-case-study) — Agent Learning from Human Feedback research
- [Da Vinci Implementation Guide](https://www.hl7.org/fhir/us/davinci-pas/) — Healthcare prior authorization standards
```

### 24b) Create .env.example
```
OPENAI_API_KEY=sk-your-key-here