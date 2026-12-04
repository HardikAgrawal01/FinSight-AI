import streamlit as st

from backend.dashboard import (
    total_income,
    total_expense,
    net_balance,
    category_pie_chart,
    income_expense_chart,
    monthly_trend_chart,
    balance_chart,
    top_merchants_chart,
)

from backend.utils import get_session_df
from frontend.components import (
    render_metric_cards,
    render_empty_state,
)


def render_dashboard():
    df = get_session_df()

    if df is None:
        render_empty_state()
        return

    # -------------------
    # KPI CARDS
    # -------------------
    render_metric_cards(
        income=total_income(df),
        expense=total_expense(df),
        balance=net_balance(df),
    )

    st.write("")

    # -------------------
    # ROW 1
    # -------------------
    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.plotly_chart(category_pie_chart(df), width="stretch")

    with col2:
        with st.container(border=True):
            st.plotly_chart(income_expense_chart(df), width="stretch")

    # -------------------
    # ROW 2
    # -------------------
    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.plotly_chart(monthly_trend_chart(df), width="stretch")

    with col2:
        with st.container(border=True):
            st.plotly_chart(balance_chart(df), width="stretch")

    # -------------------
    # ROW 3
    # -------------------
    with st.container(border=True):
        st.plotly_chart(top_merchants_chart(df), width="stretch")

    # -------------------
    # TRANSACTIONS EXPLORER
    # -------------------
    with st.container(border=True):
        st.subheader("🧾 Transactions")
        fcol1, fcol2 = st.columns([2, 1])
        search = fcol1.text_input(
            "Search description",
            placeholder="Filter by merchant or keyword...",
            label_visibility="collapsed",
        )
        categories = ["All"] + sorted(df["category"].dropna().unique().tolist())
        selected_cat = fcol2.selectbox(
            "Category",
            categories,
            label_visibility="collapsed",
        )

        filtered = df.copy()
        if selected_cat != "All":
            filtered = filtered[filtered["category"] == selected_cat]
        if search.strip():
            filtered = filtered[
                filtered["description"].str.contains(search.strip(), case=False, na=False)
            ]

        display_df = filtered.sort_values("date", ascending=False).copy()
        display_df["date"] = display_df["date"].dt.strftime("%d %b %Y")
        st.dataframe(display_df, width="stretch", hide_index=True)