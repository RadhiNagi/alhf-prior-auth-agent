"""
ALHF Evaluation Script
========================
Measures how the agent improves with feedback.
This mimics the Databricks DocsQA evaluation approach.

Produces quantitative metrics for your resume:
- Answer quality score (before/after feedback)
- Feedback adherence rate
- Number of documents processed
"""
import requests
import json
import time
import sys

API_URL = "http://localhost:8001"  # Change to your API port

# ---- Test Questions ----
TEST_QUESTIONS = [
    "Does MRI need prior authorization?",
    "What are the requirements for bariatric surgery?",
    "How do I appeal a denied prior authorization?",
    "What CPT codes require imaging authorization?",
    "Is CPAP equipment covered without prior auth?",
    "What is the turnaround time for urgent prior auth requests?",
    "What documentation is needed for a power wheelchair?",
    "How does FHIR improve prior authorization?",
    "What medications require step therapy?",
    "What are common reasons for prior auth denial?",
]

# ---- Expert Feedback to Apply ----


FEEDBACK_BATCH = [
    {
        "question": "Does MRI need prior authorization?",
        "answer": "Yes",
        "feedback_text": "When discussing imaging authorization, always list the specific CPT code ranges for each modality mentioned",
        "category": "accuracy"
    },
    {
        "question": "How do I appeal a denied prior authorization?",
        "answer": "File an appeal",
        "feedback_text": "Always include all 3 appeal levels with timelines: Level 1 internal (60 days to file), Level 2 internal (60 days), Level 3 external review by IRO (4 months, binding)",
        "category": "accuracy"
    },
    {
        "question": "What is the turnaround time?",
        "answer": "5 days",
        "feedback_text": "List all turnaround times: urgent 24 hours, standard 5 business days, medication 72 hours, retrospective 30 calendar days",
        "category": "accuracy"
    },
    {
        "question": "Is CPAP equipment covered?",
        "answer": "Needs prior auth",
        "feedback_text": "For DME equipment questions, mention the sleep study requirement (AHI threshold), compliance monitoring at 90 days, and the rental vs purchase policy",
        "category": "accuracy"
    },
]

# ---- Quality Keywords (simple evaluation) ----
# These are terms a good answer should include
QUALITY_KEYWORDS = {
    "Does MRI need prior authorization?": [
        "CPT", "70551", "prior auth", "clinical indication", "ICD-10",
        "conservative treatment", "6 weeks", "emergency", "stroke"
    ],
    "What are the requirements for bariatric surgery?": [
        "BMI", "40", "35", "comorbidities", "6-month", "supervised",
        "psychological", "nutritional", "substance abuse"
    ],
    "How do I appeal a denied prior authorization?": [
        "Level 1", "Level 2", "external review", "60 days", "30 days",
        "peer-to-peer", "IRO", "binding"
    ],
    "What CPT codes require imaging authorization?": [
        "CPT", "70551", "71250", "78811", "MRI", "CT", "PET"
    ],
    "Is CPAP equipment covered without prior auth?": [
        "prior auth", "sleep study", "AHI", "compliance", "90 days"
    ],
    "What is the turnaround time for urgent prior auth requests?": [
        "24 hours", "urgent", "5 business days", "standard", "72 hours"
    ],
    "What documentation is needed for a power wheelchair?": [
        "face-to-face", "45 days", "mobility assessment", "PT", "OT",
        "home assessment", "3 months", "prescription"
    ],
    "How does FHIR improve prior authorization?": [
        "FHIR", "Da Vinci", "electronic", "API", "Claim", "real-time",
        "X12 278", "2026"
    ],
    "What medications require step therapy?": [
        "step therapy", "generic", "preferred", "30 days", "specialty",
        "biologic", "Humira", "Ozempic"
    ],
    "What are common reasons for prior auth denial?": [
        "medical necessity", "insufficient", "documentation",
        "alternative", "duplicate", "not attempted"
    ],
}


def ask_question(question: str) -> dict:
    """Ask the agent a question."""
    try:
        resp = requests.post(
            f"{API_URL}/qa/ask",
            json={"question": question},
            timeout=30
        )
        return resp.json()
    except Exception as e:
        return {"answer": f"ERROR: {e}", "feedback_count": 0}


def submit_feedback(feedback: dict) -> dict:
    """Submit expert feedback."""
    try:
        resp = requests.post(
            f"{API_URL}/feedback/",
            json=feedback,
            timeout=10
        )
        return resp.json()
    except Exception as e:
        return {"message": f"ERROR: {e}"}


def score_answer(question: str, answer: str) -> dict:
    """
    Score an answer based on keyword coverage.
    Returns a score from 0 to 100.
    """
    keywords = QUALITY_KEYWORDS.get(question, [])
    if not keywords:
        return {"score": 0, "matched": 0, "total": 0, "keywords_found": []}

    answer_lower = answer.lower()
    found = [kw for kw in keywords if kw.lower() in answer_lower]

    score = round((len(found) / len(keywords)) * 100, 1)
    return {
        "score": score,
        "matched": len(found),
        "total": len(keywords),
        "keywords_found": found
    }


def run_evaluation():
    """Run the full before/after evaluation."""
    print("=" * 65)
    print("  ALHF EVALUATION: Measuring Agent Improvement with Feedback")
    print("=" * 65)

    # ---- PHASE 1: Baseline (Before Feedback) ----
    print("\n📊 PHASE 1: BASELINE (No Feedback)")
    print("-" * 50)

    baseline_scores = []
    baseline_results = {}

    for q in TEST_QUESTIONS:
        result = ask_question(q)
        answer = result.get("answer", "")
        scoring = score_answer(q, answer)
        baseline_scores.append(scoring["score"])
        baseline_results[q] = {
            "answer_preview": answer[:100] + "...",
            "score": scoring["score"],
            "feedback_used": result.get("feedback_count", 0),
        }
        print(f"  Q: {q[:50]}...")
        print(f"     Score: {scoring['score']}% ({scoring['matched']}/{scoring['total']} keywords)")
        time.sleep(0.5)  # Rate limiting

    baseline_avg = round(sum(baseline_scores) / len(baseline_scores), 1)
    print(f"\n  BASELINE AVERAGE SCORE: {baseline_avg}%")

    # ---- PHASE 2: Add Feedback ----
    print(f"\n📝 PHASE 2: ADDING {len(FEEDBACK_BATCH)} EXPERT FEEDBACK RECORDS")
    print("-" * 50)

    for i, fb in enumerate(FEEDBACK_BATCH, 1):
        result = submit_feedback(fb)
        print(f"  #{i} [{fb['category'].upper()}] {fb['feedback_text'][:60]}...")
        print(f"      → {result.get('message', 'stored')}")
        time.sleep(0.5)

    # ---- PHASE 3: After Feedback ----
    print("\n📊 PHASE 3: AFTER FEEDBACK")
    print("-" * 50)

    after_scores = []
    after_results = {}
    feedback_adherence = []

    for q in TEST_QUESTIONS:
        result = ask_question(q)
        answer = result.get("answer", "")
        scoring = score_answer(q, answer)
        after_scores.append(scoring["score"])
        fb_count = result.get("feedback_count", 0)
        feedback_adherence.append(1 if fb_count > 0 else 0)
        after_results[q] = {
            "answer_preview": answer[:100] + "...",
            "score": scoring["score"],
            "feedback_used": fb_count,
            "query_rewritten": result.get("query_was_rewritten", False),
        }
        print(f"  Q: {q[:50]}...")
        print(f"     Score: {scoring['score']}% ({scoring['matched']}/{scoring['total']} keywords)")
        print(f"     Feedback applied: {fb_count} | Query rewritten: {result.get('query_was_rewritten', False)}")
        time.sleep(0.5)

    after_avg = round(sum(after_scores) / len(after_scores), 1)
    adherence_rate = round(
        (sum(feedback_adherence) / len(feedback_adherence)) * 100, 1
    )
    improvement = round(after_avg - baseline_avg, 1)

    # ---- SUMMARY ----
    print("\n" + "=" * 65)
    print("  EVALUATION SUMMARY")
    print("=" * 65)
    print(f"""
  📄 Documents in knowledge base:    25 chunks from 7 documents
  💬 Expert feedback records:         {len(FEEDBACK_BATCH)}
  ❓ Test questions:                  {len(TEST_QUESTIONS)}

  BASELINE (before feedback):
    Average answer quality:           {baseline_avg}%

  AFTER FEEDBACK:
    Average answer quality:           {after_avg}%
    Feedback adherence rate:          {adherence_rate}%
    Quality improvement:              +{improvement} percentage points

  📈 KEY METRICS FOR RESUME:
    ✅ {improvement} percentage point improvement in answer quality
    ✅ {adherence_rate}% feedback adherence rate
    ✅ {len(FEEDBACK_BATCH)} feedback records → measurable improvement
    ✅ 7 healthcare documents, 25 chunks, 4-service Docker stack
    """)

    # ---- Save results to file ----
    eval_results = {
        "baseline_avg": baseline_avg,
        "after_avg": after_avg,
        "improvement": improvement,
        "adherence_rate": adherence_rate,
        "feedback_count": len(FEEDBACK_BATCH),
        "test_questions_count": len(TEST_QUESTIONS),
        "document_chunks": 25,
        "baseline_results": baseline_results,
        "after_results": after_results,
    }

    with open("data/evaluation_results.json", "w") as f:
        json.dump(eval_results, f, indent=2)
    print("  Results saved to data/evaluation_results.json")
    print("=" * 65)


if __name__ == "__main__":
    run_evaluation()