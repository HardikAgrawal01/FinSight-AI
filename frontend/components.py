import streamlit as st


def inject_custom_css():
    # Lightweight styling for clean fintech cards, subtle backgrounds, and spacing
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
        }
        .hero-banner {
            background: linear-gradient(135deg, #0F172A 0%, #0F766E 100%);
            color: #FFFFFF;
            padding: 1.25rem 1.6rem;
            border-radius: 14px;
            margin-bottom: 1.1rem;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.08);
        }
        .hero-title {
            font-size: 1.65rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: -0.02em;
        }
        .hero-subtitle {
            font-size: 0.95rem;
            color: #CBD5E1;
            margin: 0.3rem 0 0 0;
        }
        .hero-badge {
            display: inline-block;
            margin-top: 0.65rem;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.14);
            color: #E2E8F0;
            font-size: 0.78rem;
            font-weight: 500;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }
        .kpi-income { border-left: 5px solid #10B981; }
        .kpi-expense { border-left: 5px solid #EF4444; }
        .kpi-balance { border-left: 5px solid #0D9488; }
        .kpi-label {
            font-size: 0.82rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .kpi-value {
            font-size: 1.55rem;
            font-weight: 700;
            color: #0F172A;
            margin-top: 0.25rem;
        }
        .qa-question-bar {
            background: #F0FDFA;
            border-left: 4px solid #0D9488;
            padding: 0.55rem 0.85rem;
            border-radius: 8px;
            margin-bottom: 0.6rem;
        }
        .qa-tag {
            font-size: 0.72rem;
            font-weight: 700;
            color: #0F766E;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        /* White background for bordered Streamlit containers (charts & Q&A cards) */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border-radius: 12px;
            border-color: #E2E8F0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header():
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-title">FINSIGHT-AI</div>
            <div class="hero-subtitle">
                Upload a bank statement PDF to get instant spending analytics and ask AI questions about your transactions.
            </div>
            <div class="hero-badge">🔒 Privacy-First &bull; Processed in memory only &bull; Never saved to disk</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_cards(income: float, expense: float, balance: float):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f"""
            <div class="kpi-card kpi-income">
                <div class="kpi-label">Total Income</div>
                <div class="kpi-value">₹{income:,.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="kpi-card kpi-expense">
                <div class="kpi-label">Total Expense</div>
                <div class="kpi-value">₹{expense:,.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f"""
            <div class="kpi-card kpi-balance">
                <div class="kpi-label">Current Balance</div>
                <div class="kpi-value">₹{balance:,.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_loader(message: str = "Processing your statement..."):
    return st.spinner(message)


def render_empty_state():
    with st.container(border=True):
        st.write("Use the **sidebar on the left** to upload your bank statement PDF (up to 1 MB).")
        c1, c2, c3 = st.columns(3)
        c1.info("📄 **Auto Extraction**\n\nReads transaction tables directly from your PDF.")
        c2.success("📊 **Visual Dashboard**\n\nCategory breakdown, cash flow, and top merchants.")
        c3.warning("💬 **AI Chat Q&A**\n\nAsk plain-English questions powered by Python + RAG.")


def render_error(message: str):
    st.error(message)