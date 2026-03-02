"""
Feedback-Aware Query Rewriter
===============================
Modifies search queries based on relevant expert feedback.

This is part of the ASSIGNMENT solution:
- Feedback tagged as "retrieval" or "scope" → changes the SEARCH QUERY
- This means the agent finds DIFFERENT documents based on feedback

Story: The librarian learns that when someone asks about "imaging",
they ALWAYS want CPT codes too. So the librarian automatically
adds "CPT codes" to the search.

Without feedback: search("Does imaging need auth?")
With feedback:    search("imaging prior auth CPT codes MRI CT PET")
                  → Gets more specific, better documents!
"""
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate


class FeedbackAwareQueryRewriter:
    """Rewrites search queries incorporating expert feedback."""

    def __init__(self):
        # gpt-4o-mini is cheap and fast — perfect for query rewriting
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a search query optimizer for a healthcare 
prior authorization knowledge base. Given a user question and relevant 
expert feedback from past interactions, rewrite the search query to better 
find the right documents.

Rules:
1. If feedback mentions specific terms (CPT codes, forms, etc.), include them
2. If feedback mentions scope limitations, narrow the query
3. If no feedback is relevant, return the original query unchanged
4. Keep queries concise (under 20 words)
5. Focus on healthcare/prior authorization terminology

Expert Feedback (if any):
{feedback_context}
"""),
            ("human", "Original question: {question}\n\nRewritten search query:")
        ])

    def rewrite(self, question: str, relevant_feedback: list) -> str:
        """
        Rewrite the query incorporating retrieval-related feedback.

        Args:
            question: Original user question
            relevant_feedback: List of feedback dicts with 'feedback_text' and 'similarity'

        Returns:
            Rewritten query string
        """
        # Format feedback for the prompt
        if relevant_feedback:
            feedback_context = "\n".join([
                f"- {fb['feedback_text']} (relevance: {fb['similarity']:.2f})"
                for fb in relevant_feedback
            ])
        else:
            feedback_context = "No relevant feedback available."

        # Call the LLM to rewrite
        chain = self.prompt | self.llm
        result = chain.invoke({
            "question": question,
            "feedback_context": feedback_context
        })

        rewritten = result.content.strip().strip('"')

        # If LLM returned empty or same, use original
        if not rewritten:
            return question

        return rewritten