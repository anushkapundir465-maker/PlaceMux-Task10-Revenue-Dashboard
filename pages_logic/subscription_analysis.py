from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st


def render_subscription_analysis(data: dict[str, Any]) -> None:
    st.header("Subscription Analysis")
    st.caption("Compare user segments and revenue contribution by plan.")

    users = data["users"].copy()
    transactions = data["transactions"].copy()
    if users.empty or transactions.empty:
        st.info("Insufficient data to render subscription analytics.")
        return

    users = users.dropna(subset=["user_id"])
    transactions = transactions.dropna(subset=["transaction_id"])

    plan_counts = users["subscription_plan"].fillna("Free").value_counts().reset_index()
    plan_counts.columns = ["subscription_plan", "user_count"]

    plan_revenue = transactions.groupby("subscription_plan", as_index=False)["amount"].sum()
    plan_revenue = plan_revenue.rename(columns={"amount": "revenue"})

    arpu = transactions.groupby("subscription_plan", as_index=False)["amount"].mean().rename(columns={"amount": "arpu"})
    analysis = plan_counts.merge(plan_revenue, on="subscription_plan", how="left").merge(arpu, on="subscription_plan", how="left")
    analysis = analysis.fillna({"revenue": 0, "arpu": 0})

    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(analysis, values="user_count", names="subscription_plan", title="User Distribution by Plan")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(analysis, x="subscription_plan", y="revenue", title="Revenue by Plan")
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(analysis, use_container_width=True)
