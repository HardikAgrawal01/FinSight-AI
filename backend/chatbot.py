import html
import streamlit as st
from backend.rag import answer_question
from backend.utils import (
    get_session_df,
    get_chat_history,
    append_chat_message,
)
from frontend.components import render_empty_state

QUICK_PROMPTS = [
    "What is my current balance?",
    "How much did I spend on food?",
    "Top 5 biggest expenses",
    "Who are you?",
]


def _run_and_save_query(df, question: str) -> None:
    question = question.strip()
    if not question:
        return

    # with st.spinner("Analyzing your transactions..."):
    #     answer = answer_question(df, question)
    status_slot = st.empty()
    with status_slot.status(f"Query running: {question}", state="running"):
        answer = answer_question(df, question)
    status_slot.empty()

    append_chat_message("user", question)
    append_chat_message("assistant", answer)


def render_chatbot():
    df = get_session_df()
    if df is None:
        render_empty_state()
        return

    # 1. Fixed query box at the TOP (never jumps or shuffles)
    with st.container(border=True):
        with st.form("chat_query_form", clear_on_submit=True, border=False):
            col_input, col_btn = st.columns([5, 1], vertical_alignment="center")
            with col_input:
                user_query = st.text_input(
                    "Ask about your transactions",
                    placeholder="Ask anything about your statement (e.g., How much did I spend on food?)",
                    label_visibility="collapsed",
                )
            with col_btn:
                submitted = st.form_submit_button("Ask", type="primary", width="stretch")

        # Quick starter prompt chips + Clear Chat button
        chip_cols = st.columns([1, 1, 1, 1, 0.8])
        clicked_prompt = None
        for idx, sample in enumerate(QUICK_PROMPTS):
            if chip_cols[idx].button(sample, key=f"quick_prompt_{idx}", width="stretch"):
                clicked_prompt = sample

        history = get_chat_history()
        if history and chip_cols[-1].button("🗑️ Clear", key="clear_chat_btn", width="stretch"):
            st.session_state["chat_history"] = []
            st.rerun()

    # Handle either typed form submission or quick prompt click
    active_question = user_query if submitted else clicked_prompt
    if active_question:
        _run_and_save_query(df, active_question)
        history = get_chat_history()

    # 2. Ladder of recent queries below (LATEST at top -> OLDEST at bottom)
    if not history:
        st.info("Type a question above or click one of the quick prompts to get started.")
        return

    # Pair each (user, assistant) turn and show newest first
    qa_pairs = [
        (history[i]["content"], history[i + 1]["content"])
        for i in range(0, len(history) - 1, 2)
    ]

    total = len(qa_pairs)
    for offset, (question_text, answer_text) in enumerate(reversed(qa_pairs)):
        turn_number = total - offset
        safe_question = html.escape(question_text)
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="qa-question-bar">
                    <div class="qa-tag">Query #{turn_number}</div>
                    <div><strong>{safe_question}</strong></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(answer_text)