"""
ALHF Prior-Auth Knowledge Agent — Streamlit Dashboard
=======================================================
Two tabs:
  1. Ask Questions — chat with the agent
  2. Give Feedback — teach the agent (ALHF!)
  
Sidebar shows feedback stats and learning progress.
"""
import streamlit as st
import requests
import os
import json

# API URL — inside Docker, services talk by name
API_URL = os.getenv("API_URL", "http://api:8000")

# ---- Page Config ----
st.set_page_config(
    page_title="ALHF Prior-Auth Agent",
    page_icon="🧠",
    layout="wide"
)

# ---- Sidebar ----
with st.sidebar:
    st.title("🧠 ALHF Agent")
    st.caption("Agent Learning from Human Feedback")

    # Show system stats
    st.divider()
    st.subheader("📊 System Stats")
    try:
        stats = requests.get(f"{API_URL}/stats", timeout=5).json()
        col1, col2 = st.columns(2)
        col1.metric(
            "📄 Documents",
            stats.get("documents", {}).get("total_documents", 0)
        )
        col2.metric(
            "💬 Feedback",
            stats.get("feedback", {}).get("total_feedback_records", 0)
        )
    except Exception:
        st.warning("⚠️ Cannot connect to API")

    # How ALHF works explanation
    st.divider()
    st.subheader("💡 How ALHF Works")
    st.markdown("""
    1. **Ask** a question → get an answer
    2. **Give feedback** in plain English
    3. **Ask again** → answer improves!
    
    The agent remembers your feedback and 
    applies it to ALL future similar questions.
    """)

    st.divider()
    st.subheader("📋 Sample Questions")
    st.markdown("""
    - Does MRI need prior authorization?
    - What are the requirements for bariatric surgery?
    - How do I appeal a denied prior auth?
    - What CPT codes require imaging authorization?
    - Is CPAP equipment covered without prior auth?
    - What is FHIR and Da Vinci?
    - How long does a standard prior auth take?
    """)

# ---- Main Content ----
st.title("🧠 ALHF Prior-Auth Knowledge Agent")
st.caption(
    "A healthcare AI agent that learns from natural language feedback "
    "— inspired by Databricks ALHF research"
)

# Two tabs
tab1, tab2, tab3 = st.tabs([
    "💬 Ask Questions",
    "📝 Give Feedback",
    "📊 Feedback History"
])

# =============== TAB 1: Ask Questions ===============
with tab1:
    st.subheader("Ask a Prior Authorization Question")

    question = st.text_input(
        "Your question:",
        placeholder="e.g., Does MRI need prior authorization?",
        key="question_input"
    )

    if st.button("🔍 Get Answer", type="primary") and question:
        with st.spinner("Thinking (checking feedback + searching docs)..."):
            try:
                response = requests.post(
                    f"{API_URL}/qa/ask",
                    json={"question": question},
                    timeout=30
                ).json()

                # Display answer
                st.markdown("### Answer")
                st.markdown(response.get("answer", "No answer received"))

                # Metrics row
                st.divider()
                col1, col2, col3, col4 = st.columns(4)
                col1.metric(
                    "💬 Feedback Applied",
                    response.get("feedback_count", 0)
                )
                col2.metric(
                    "📄 Sources Used",
                    len(response.get("sources", []))
                )
                col3.metric(
                    "🔄 Query Rewritten",
                    "Yes" if response.get("query_was_rewritten") else "No"
                )
                col4.metric(
                    "🔍 Total Feedback Found",
                    response.get("total_feedback_found", 0)
                )

                # Show details in expanders
                if response.get("query_was_rewritten"):
                    with st.expander("🔄 Query Rewriting Details"):
                        st.markdown(f"**Original:** {response.get('original_query')}")
                        st.markdown(f"**Rewritten:** {response.get('rewritten_query')}")

                if response.get("feedback_applied"):
                    with st.expander("📋 Feedback Rules Applied"):
                        for i, fb in enumerate(response["feedback_applied"], 1):
                            st.markdown(f"**Rule {i}:** {fb}")

                with st.expander("📄 Source Documents"):
                    for source in response.get("sources", []):
                        st.markdown(f"- {source}")

                # Store for feedback tab
                st.session_state["last_question"] = question
                st.session_state["last_answer"] = response.get("answer", "")

            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to API. Is Docker running?")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# =============== TAB 2: Give Feedback ===============
with tab2:
    st.subheader("Teach the Agent (ALHF)")
    st.markdown(
        "Give feedback in **plain English**. The agent will apply your "
        "corrections to all future similar questions automatically."
    )

    # Show last Q&A if available
    if "last_question" in st.session_state:
        st.info(f"**Last Question:** {st.session_state['last_question']}")
        last_ans = st.session_state.get("last_answer", "")
        if len(last_ans) > 300:
            last_ans = last_ans[:300] + "..."
        st.info(f"**Last Answer:** {last_ans}")
    else:
        st.info("Ask a question first in the 'Ask Questions' tab, then come here to give feedback.")

    # Feedback form
    feedback_text = st.text_area(
        "Your feedback (natural language):",
        placeholder="e.g., 'Always include turnaround times when discussing prior auth decisions'",
        height=100
    )

    category = st.selectbox(
        "Feedback Category:",
        ["accuracy", "response_style", "retrieval", "scope"],
        help="""
        - accuracy: Fix factual errors → changes WHAT the agent says
        - response_style: Change formatting/presentation → changes HOW it says it
        - retrieval: Improve document search → changes WHAT documents are found
        - scope: Define topic boundaries → changes query scope
        """
    )

    # Category explanation
    category_explanations = {
        "accuracy": "🎯 Changes the CONTENT of answers (facts, codes, requirements)",
        "response_style": "🎨 Changes HOW answers are presented (format, detail level)",
        "retrieval": "🔍 Changes WHICH documents are searched (search query rewriting)",
        "scope": "📏 Changes the SCOPE of what's searched (narrowing/broadening)",
    }
    st.caption(category_explanations.get(category, ""))

    if st.button("✅ Submit Feedback", type="primary") and feedback_text:
        with st.spinner("Storing feedback..."):
            try:
                response = requests.post(
                    f"{API_URL}/feedback/",
                    json={
                        "question": st.session_state.get("last_question", "general"),
                        "answer": st.session_state.get("last_answer", ""),
                        "feedback_text": feedback_text,
                        "category": category
                    },
                    timeout=10
                ).json()

                st.success(f"✅ {response.get('message', 'Feedback stored!')}")
                st.metric(
                    "Total Feedback Stored",
                    response.get("total_feedback_count", 0)
                )
                st.balloons()

            except Exception as e:
                st.error(f"Error: {str(e)}")

    # Example feedback suggestions
    with st.expander("💡 Example Feedback Ideas"):
        st.markdown("""
        Try these to see the agent learn:
        
        **Accuracy:**
        - "Always include CPT code ranges when discussing imaging procedures"
        - "Mention the 6-week conservative treatment requirement for musculoskeletal MRI"
        
        **Response Style:**
        - "Include turnaround times for all prior auth decisions"
        - "Always list the required documentation as a checklist"
        
        **Retrieval:**
        - "When asked about surgery, also search for related imaging requirements"
        - "Include FHIR/Da Vinci references when discussing electronic prior auth"
        
        **Scope:**
        - "Focus only on commercial insurance, not Medicare/Medicaid"
        - "Include both inpatient and outpatient requirements"
        """)

# =============== TAB 3: Feedback History ===============
with tab3:
    st.subheader("All Expert Feedback")
    st.markdown("Everything the agent has learned from experts.")

    try:
        response = requests.get(
            f"{API_URL}/feedback/",
            timeout=5
        ).json()

        feedback_list = response.get("feedback", [])
        stats = response.get("stats", {})

        st.metric("Total Feedback Records", stats.get("total_feedback_records", 0))

        if feedback_list:
            for i, fb in enumerate(feedback_list, 1):
                with st.expander(
                    f"#{i} [{fb.get('category', 'N/A').upper()}] "
                    f"{fb.get('feedback_text', '')[:80]}..."
                ):
                    st.markdown(f"**Feedback:** {fb.get('feedback_text', '')}")
                    st.markdown(f"**Category:** {fb.get('category', '')}")
                    st.markdown(f"**Original Question:** {fb.get('original_question', '')}")
                    st.markdown(f"**Date:** {fb.get('created_at', 'N/A')}")
        else:
            st.info("No feedback yet. Go to 'Give Feedback' tab to teach the agent!")

    except Exception:
        st.warning("Cannot load feedback history.")