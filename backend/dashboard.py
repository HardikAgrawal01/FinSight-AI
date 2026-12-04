import pandas as pd
import plotly.express as px

def total_income(df: pd.DataFrame) -> float:
    return df["credit"].sum()

def total_expense(df: pd.DataFrame) -> float:
    return df["debit"].sum()

def net_balance(df: pd.DataFrame) -> float:
    return df.sort_values("date")["balance"].iloc[-1]

def spend_by_category(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("category")["debit"].sum().sort_values(ascending=False).reset_index())

def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    temp = df.copy()

    temp["month"] = (temp["date"].dt.to_period("M").astype(str))

    return (
        temp.groupby("month")[["credit", "debit"]]
        .sum()
        .reset_index()
    )


def top_merchants(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    return (
        df.groupby("description")["debit"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
    )


# ---------------------------
# PLOTLY CHARTS
# ---------------------------


def _style_chart(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=50, l=16, r=16, b=16),
        font=dict(color="#0F172A"),
        title_font=dict(size=16, color="#0F172A"),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E2E8F0")
    return fig


def category_pie_chart(df):
    data = spend_by_category(df)

    fig = px.pie(
        data,
        names="category",
        values="debit",
        hole=0.45,
        title="Spending by Category",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )

    return _style_chart(fig)


def income_expense_chart(df):
    data = pd.DataFrame({
        "Type": ["Income", "Expense"],
        "Amount": [total_income(df), total_expense(df)],
    })

    fig = px.bar(
        data,
        x="Type",
        y="Amount",
        text="Amount",
        title="Income vs Expense",
        color="Type",
        color_discrete_map={
            "Income": "#10B981",
            "Expense": "#EF4444",
        },
    )
    fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside")

    return _style_chart(fig)


def monthly_trend_chart(df):
    data = monthly_trend(df)

    fig = px.line(
        data,
        x="month",
        y=["credit", "debit"],
        markers=True,
        title="Monthly Cash Flow",
        color_discrete_sequence=["#10B981", "#EF4444"],
    )

    return _style_chart(fig)


def balance_chart(df):
    data = df.sort_values("date")

    fig = px.area(
        data,
        x="date",
        y="balance",
        title="Balance Trend",
        color_discrete_sequence=["#0D9488"],
    )

    return _style_chart(fig)


def top_merchants_chart(df):
    data = top_merchants(df, 10)

    fig = px.bar(
        data,
        x="debit",
        y="description",
        orientation="h",
        title="Top Merchants",
        text="debit",
        color="debit",
        color_continuous_scale="Teal",
    )
    fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside")

    return _style_chart(fig)