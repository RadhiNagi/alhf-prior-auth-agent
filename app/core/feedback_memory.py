"""
ALHF Feedback Memory Store
============================
THE HEART OF THE PROJECT - This is what makes it ALHF!

What it does:
- Stores expert feedback as vector embeddings
- When a NEW question comes in, finds RELEVANT past feedback
- Solves two challenges:
  1. SCOPING: "When should this feedback apply?" (semantic similarity)
  2. ASSIGNMENT: "Which part of the system should change?" (category tags)

Story: This is the SENIOR NURSE'S NOTEBOOK.
When she corrects the AI, the correction is written down.
When a similar question comes later, the notebook is checked first.
"""
from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass, asdict
import chromadb
from langchain_openai import OpenAIEmbeddings


@dataclass
class FeedbackRecord:
    """One piece of expert feedback."""
    id: str                        # Unique identifier
    original_question: str         # What was asked
    original_answer: str           # What the agent answered
    feedback_text: str             # Expert correction: "Always mention CPT codes"
    feedback_category: str         # "accuracy", "retrieval", "response_style", "scope"
    created_at: str                # When the feedback was given


class FeedbackMemory:
    """
    The ALHF feedback memory store.

    Design decisions:
    1. We embed BOTH the question AND feedback together
       → This helps with SCOPING (knowing when to apply feedback)
    2. We tag feedback with categories
       → This helps with ASSIGNMENT (knowing which component to change)
    3. We use a relevance threshold
       → Prevents applying irrelevant feedback
    """

    def __init__(self, host: str = "chromadb", port: int = 8000):
        self.client = chromadb.HttpClient(host=host, port=port)
        self.embeddings = OpenAIEmbeddings()

        # Separate collection for feedback (not mixed with documents!)
        self.collection = self.client.get_or_create_collection(
            name="alhf_feedback",
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )

    def store_feedback(self, record: FeedbackRecord) -> str:
        """
        Store expert feedback with semantic embedding.

        KEY INSIGHT: We embed the combination of question + feedback.
        This way, the feedback is found when SIMILAR questions are asked,
        not just the EXACT same question.

        Example:
          Question: "Does MRI need prior auth?"
          Feedback: "Always include the CPT code range"

          Later, question: "Is CT scan authorized?"
          → Feedback is found because both are about imaging authorization!
        """
        # Combine question context + feedback for embedding
        combined_text = (
            f"Question context: {record.original_question}\n"
            f"Expert feedback: {record.feedback_text}"
        )

        # Get embedding from OpenAI
        embedding = self.embeddings.embed_query(combined_text)

        # Store in ChromaDB
        self.collection.add(
            ids=[record.id],
            embeddings=[embedding],
            documents=[combined_text],
            metadatas=[{
                "feedback_text": record.feedback_text,
                "category": record.feedback_category,
                "original_question": record.original_question,
                "created_at": record.created_at,
            }]
        )

        return record.id

    def retrieve_relevant_feedback(
        self,
        query: str,
        top_k: int = 5,
        relevance_threshold: float = 0.6,
        category_filter: Optional[str] = None
    ) -> List[dict]:
        """
        Find feedback relevant to the current question.

        This solves SCOPING:
        - Only feedback similar to the current query is retrieved
        - Threshold prevents irrelevant feedback from being applied

        Args:
            query: The current user question
            top_k: Maximum number of feedback items to return
            relevance_threshold: Minimum similarity score (0-1)
            category_filter: Only return feedback of this category
        """
        if self.collection.count() == 0:
            return []

        # Embed the current question
        query_embedding = self.embeddings.embed_query(query)

        # Build filter
        where_filter = None
        if category_filter:
            where_filter = {"category": category_filter}

        # Search for similar feedback
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            where=where_filter,
            include=["metadatas", "distances", "documents"]
        )

        # Filter by relevance threshold
        relevant_feedback = []
        if results and results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                distance = results["distances"][0][i]
                similarity = 1 - distance  # Convert distance to similarity

                if similarity >= relevance_threshold:
                    metadata = results["metadatas"][0][i]
                    relevant_feedback.append({
                        "id": results["ids"][0][i],
                        "feedback_text": metadata["feedback_text"],
                        "category": metadata["category"],
                        "similarity": round(similarity, 3),
                        "original_question": metadata["original_question"],
                    })

        # Sort by similarity (most relevant first)
        relevant_feedback.sort(key=lambda x: x["similarity"], reverse=True)
        return relevant_feedback

    def get_stats(self) -> dict:
        """Get feedback memory statistics."""
        return {
            "total_feedback_records": self.collection.count(),
            "collection_name": "alhf_feedback",
        }

    def get_all_feedback(self) -> List[dict]:
        """Get all stored feedback (for dashboard display)."""
        if self.collection.count() == 0:
            return []

        results = self.collection.get(
            include=["metadatas", "documents"]
        )

        feedback_list = []
        if results and results["ids"]:
            for i in range(len(results["ids"])):
                metadata = results["metadatas"][i]
                feedback_list.append({
                    "id": results["ids"][i],
                    "feedback_text": metadata.get("feedback_text", ""),
                    "category": metadata.get("category", ""),
                    "original_question": metadata.get("original_question", ""),
                    "created_at": metadata.get("created_at", ""),
                })

        return feedback_list