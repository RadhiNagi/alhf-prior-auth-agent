"""
Complete ALHF RAG Pipeline
============================
Orchestrates the full flow:
  Question → Feedback Retrieval → Query Rewrite → Document Search → Response

This is the BRAIN of the project. It coordinates:
- FeedbackMemory (the notebook)
- QueryRewriter (improves search)
- VectorStore (finds documents)
- ResponseGenerator (writes answer)
"""
from app.core.feedback_memory import FeedbackMemory
from app.core.query_rewriter import FeedbackAwareQueryRewriter
from app.core.response_generator import FeedbackAwareResponseGenerator
from app.services.vector_store import VectorStoreService


class ALHFPipeline:
    """
    The complete ALHF RAG pipeline.

    Interview explanation:
    "The pipeline first retrieves relevant expert feedback using semantic
    similarity, then splits it by category — retrieval feedback goes to the
    query rewriter, response feedback goes to the answer generator. This is
    how we solve both the scoping and assignment challenges from the
    Databricks ALHF research."
    """

    def __init__(
        self,
        feedback_memory: FeedbackMemory,
        vector_store: VectorStoreService,
    ):
        self.feedback_memory = feedback_memory
        self.vector_store = vector_store
        self.query_rewriter = FeedbackAwareQueryRewriter()
        self.response_generator = FeedbackAwareResponseGenerator()

    def answer(self, question: str) -> dict:
        """
        Full ALHF pipeline:

        Step 1: Retrieve relevant feedback (SCOPING)
        Step 2: Split feedback by category (ASSIGNMENT)
        Step 3: Rewrite query with retrieval feedback
        Step 4: Search documents
        Step 5: Generate response with response feedback
        Step 6: Return everything with metadata
        """

        # ---- Step 1: Get ALL relevant feedback ----
        all_feedback = self.feedback_memory.retrieve_relevant_feedback(
            query=question,
            top_k=5,
            relevance_threshold=0.3
        )

        # ---- Step 2: Split by category (ASSIGNMENT) ----
        # Retrieval feedback → changes WHAT we search for
        retrieval_feedback = [
            f for f in all_feedback
            if f["category"] in ["retrieval", "scope"]
        ]
        # Response feedback → changes HOW we answer
        response_feedback = [
            f for f in all_feedback
            if f["category"] in ["accuracy", "response_style"]
        ]

        # ---- Step 3: Rewrite query with retrieval feedback ----
        if retrieval_feedback:
            rewritten_query = self.query_rewriter.rewrite(
                question, retrieval_feedback
            )
        else:
            rewritten_query = question  # No feedback → use original

        # ---- Step 4: Search documents using (possibly rewritten) query ----
        docs = self.vector_store.search(rewritten_query, k=4)

        # Join document chunks into context string
        context = "\n\n---\n\n".join([
            f"[Source: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
            for doc in docs
        ])

        # ---- Step 5: Generate response with response feedback ----
        result = self.response_generator.generate(
            question=question,
            context=context,
            relevant_feedback=response_feedback
        )

        # ---- Step 6: Add full metadata ----
        result.update({
            "original_query": question,
            "rewritten_query": rewritten_query,
            "query_was_rewritten": rewritten_query != question,
            "total_feedback_found": len(all_feedback),
            "retrieval_feedback_used": len(retrieval_feedback),
            "response_feedback_used": len(response_feedback),
            "sources": [doc.metadata.get("source", "unknown") for doc in docs],
        })

        return result