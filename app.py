import streamlit as st
from frontend.upload import handle_upload
from frontend.dashboard import render_dashboard
from backend.chatbot import render_chatbot
from frontend.components import inject_custom_css, render_header, render_empty_state

st.set_page_config(
    page_title="FINSIGHT-AI",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()
render_header()
handle_upload()

if st.session_state.get("transactions_df") is None:
    render_empty_state()
else:
    # segmented_control stores its value in st.session_state["active_tab"],
    # so submitting a chat query never resets back to Dashboard like st.tabs does.
    active_tab = st.segmented_control(
        "View",
        options=["📊 Dashboard", "💬 Chat"],
        default="📊 Dashboard",
        required=True,
        key="active_tab",
        label_visibility="collapsed",
    )

    if active_tab == "📊 Dashboard":
        render_dashboard()
    else:
        render_chatbot()