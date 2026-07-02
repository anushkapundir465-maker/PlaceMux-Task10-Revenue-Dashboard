from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st


def render_dashboard(data: dict[str, Any]) -> None:
    st.header("Executive Dashboard")
    st.caption("A polished snapshot of revenue health, user activity, and plan performance.")

    transactions = data["transactions"].copy()
    users = data["users"].copy()
    companies = data["companies"].copy()

    if transactions.empty:
        st.info("No transaction data available. Generate sample data to populate the dashboard.")
        return

    transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"], errors="coerce")
    transactions = transactions.dropna(subset=["transaction_date"])

    if transactions.empty:
        st.warning("No valid transaction dates were found.")
        return

    monthly_revenue = transactions.set_index("transaction_date").resample("ME")["amount"].sum().reset_index()
    monthly_revenue.columns = ["month", "revenue"]

    total_revenue = float(transactions["amount"].sum())
    monthly_revenue_value = float(monthly_revenue["revenue"].max()) if not monthly_revenue.empty else 0.0
    total_transactions = int(transactions["transaction_id"].nunique())
    active_users = int(users["user_id"].nunique()) if not users.empty else 0
    premium_users = int(users[users["subscription_plan"].astype(str).str.lower().isin(["premium", "pro", "enterprise"])]["user_id"].nunique()) if not users.empty else 0
    arpu = total_revenue / active_users if active_users else 0.0
    growth_pct = (monthly_revenue["revenue"].pct_change().fillna(0).iloc[-1] * 100) if len(monthly_revenue) > 1 else 0.0
    monthly_growth_pct = (monthly_revenue["revenue"].pct_change().fillna(0).iloc[-1] * 100) if len(monthly_revenue) > 1 else 0.0

    kpi_cols = st.columns(4)
    with kpi_cols[0]:
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
    with kpi_cols[1]:
        st.metric("Monthly Revenue", f"${monthly_revenue_value:,.2f}")
    with kpi_cols[2]:
        st.metric("Total Transactions", f"{total_transactions:,}")
    with kpi_cols[3]:
        st.metric("Active Users", f"{active_users:,}")

    kpi_cols2 = st.columns(4)
    with kpi_cols2[0]:
        st.metric("Premium Users", f"{premium_users:,}")
    with kpi_cols2[1]:
        st.metric("ARPU", f"${arpu:,.2f}")
    with kpi_cols2[2]:
        st.metric("Revenue Growth %", f"{growth_pct:,.2f}%")
    with kpi_cols2[3]:
        st.metric("Monthly Growth %", f"{monthly_growth_pct:,.2f}%")

    col1, col2 = st.columns(2)
    with col1:
        fig = px.line(monthly_revenue, x="month", y="revenue", markers=True, title="Monthly Revenue Trend")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        company_revenue = transactions.groupby("company_name", as_index=False)["amount"].sum()
        fig = px.bar(company_revenue, x="company_name", y="amount", title="Revenue by Company")
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        plan_revenue = transactions.groupby("subscription_plan", as_index=False)["amount"].sum()
        fig = px.pie(plan_revenue, values="amount", names="subscription_plan", title="Revenue by Subscription Plan")
        st.plotly_chart(fig, use_container_width=True)
    with col4:
        user_growth = users.copy()
        user_growth["created_at"] = pd.to_datetime(user_growth["created_at"], errors="coerce")
        user_growth = user_growth.dropna(subset=["created_at"])
        if not user_growth.empty:
            user_growth = user_growth.set_index("created_at").resample("ME").size().reset_index()
            user_growth.columns = ["month", "users"]
            fig = px.line(user_growth, x="month", y="users", markers=True, title="User Growth")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("User growth data unavailable.")

    revenue_distribution = transactions["amount"].describe().to_dict()
    st.subheader("Revenue Distribution")
    st.bar_chart(transactions["amount"].clip(upper=transactions["amount"].quantile(0.95)))
    st.caption(f"Average: ${revenue_distribution['mean']:,.2f} | Median: ${revenue_distribution['50%']:,.2f}")
