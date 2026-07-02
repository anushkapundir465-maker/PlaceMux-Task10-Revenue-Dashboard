from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def render_revenue_trends(data: dict[str, Any]) -> None:
    st.header("Revenue Trends")
    st.caption("Track growth at monthly, quarterly, and yearly intervals.")

    transactions = data["transactions"].copy()
    if transactions.empty:
        st.info("No transaction data is available yet.")
        return

    transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"], errors="coerce")
    transactions = transactions.dropna(subset=["transaction_date"])
    transactions = transactions.sort_values("transaction_date")

    if transactions.empty:
        st.warning("No valid transaction dates were found.")
        return

    transactions = transactions.set_index("transaction_date")
    monthly = transactions.resample("ME")["amount"].sum().reset_index()
    monthly.columns = ["date", "revenue"]
    monthly["growth_pct"] = monthly["revenue"].pct_change().fillna(0) * 100

    quarterly = transactions.resample("QE")["amount"].sum().reset_index()
    quarterly.columns = ["date", "revenue"]
    quarterly["growth_pct"] = quarterly["revenue"].pct_change().fillna(0) * 100

    yearly = transactions.resample("YE")["amount"].sum().reset_index()
    yearly.columns = ["date", "revenue"]
    yearly["growth_pct"] = yearly["revenue"].pct_change().fillna(0) * 100

    tabs = st.tabs(["Monthly", "Quarterly", "Yearly"])
    with tabs[0]:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=monthly["date"], y=monthly["revenue"], mode="lines+markers", name="Revenue"))
        fig.update_layout(title="Monthly Revenue Trend", xaxis_title="Month", yaxis_title="Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(monthly.tail(6).assign(growth_pct=lambda d: d["growth_pct"].map(lambda x: f"{x:.2f}%")), use_container_width=True)

    with tabs[1]:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=quarterly["date"], y=quarterly["revenue"], mode="lines+markers", name="Revenue"))
        fig.update_layout(title="Quarterly Revenue Trend", xaxis_title="Quarter", yaxis_title="Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(quarterly.tail(6).assign(growth_pct=lambda d: d["growth_pct"].map(lambda x: f"{x:.2f}%")), use_container_width=True)

    with tabs[2]:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=yearly["date"], y=yearly["revenue"], mode="lines+markers", name="Revenue"))
        fig.update_layout(title="Yearly Revenue Trend", xaxis_title="Year", yaxis_title="Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(yearly.tail(6).assign(growth_pct=lambda d: d["growth_pct"].map(lambda x: f"{x:.2f}%")), use_container_width=True)
