"""
Feedback-Aware Response Generator
====================================
Generates answers that incorporate expert feedback rules.

This is the other half of ASSIGNMENT:
- Feedback tagged as "accuracy" or "response_style" → changes the ANSWER
- The response generator follows these rules like instructions

Story: The doctor (AI) answers questions. But the senior nurse
left sticky notes with rules:
  "Always mention CPT codes"
  "Include turnaround times"
  "Cite the specific document section"

The doctor follows ALL relevant sticky notes for each answer.
"""
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate


class FeedbackAwareResponseGenerator:
    """Generates responses incorporating expert feedback."""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a healthcare prior authorization knowledge assistant.
Answer the user's question based on the provided context documents.

IMPORTANT - Expert Feedback Rules:
The following rules from domain experts MUST be followed when relevant:
{feedback_instructions}

If the expert rules conflict with the context, prioritize the expert rules
as they represent domain-specific knowledge.

Context Documents:
{context}

Guidelines:
- Be specific and cite document sections when possible
- Include relevant CPT codes, ICD-10 codes, or form numbers if available
- Mention turnaround times and deadlines when applicable
- If the answer is not in the context, say so clearly
- Keep answers concise but complete
"""),
            ("human", "{question}")
        ])

    def generate(
        self,
        question: str,
        context: str,
        relevant_feedback: list
    ) -> dict:
        """
        Generate a response with feedback rules applied.

        Args:
            question: User's question
            context: Retrieved document chunks (joined text)
            relevant_feedback: List of feedback dicts

        Returns:
            Dict with answer, applied feedback, and metadata
        """
        # Format feedback as numbered rules
        if relevant_feedback:
            feedback_instructions = "\n".join([
                f"Rule {i+1}: {fb['feedback_text']}"
                for i, fb in enumerate(relevant_feedback)
            ])
        else:
            feedback_instructions = "No specific expert rules to apply."

        # Call LLM
        chain = self.prompt | self.llm
        result = chain.invoke({
            "question": question,
            "context": context,
            "feedback_instructions": feedback_instructions
        })

        return {
            "answer": result.content,
            "feedback_applied": [
                fb["feedback_text"] for fb in relevant_feedback
            ],
            "feedback_count": len(relevant_feedback),
        }
