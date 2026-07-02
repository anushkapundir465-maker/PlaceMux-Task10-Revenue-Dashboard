from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


def render_revenue_dashboard(data: dict[str, Any]) -> None:
    st.header("Revenue Dashboard")
    st.caption("Analyze revenue across custom date ranges and business segments.")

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

    min_date = transactions["transaction_date"].min().date()
    max_date = transactions["transaction_date"].max().date()

    col1, col2, col3 = st.columns([1.5, 1.5, 1.5])
    with col1:
        start_date = st.date_input("Start date", min_date, min_value=min_date, max_value=max_date)
    with col2:
        end_date = st.date_input("End date", max_date, min_value=min_date, max_value=max_date)
    with col3:
        company_filter = st.selectbox("Company", ["All"] + sorted(transactions["company_name"].dropna().astype(str).unique().tolist()))

    plan_filter = st.selectbox("Subscription Plan", ["All"] + sorted(transactions["subscription_plan"].dropna().astype(str).unique().tolist()))

    filtered = transactions.copy()
    filtered = filtered[(filtered["transaction_date"].dt.date >= start_date) & (filtered["transaction_date"].dt.date <= end_date)]
    if company_filter != "All":
        filtered = filtered[filtered["company_name"].astype(str) == company_filter]
    if plan_filter != "All":
        filtered = filtered[filtered["subscription_plan"].astype(str) == plan_filter]

    filtered = filtered.copy()
    if filtered.empty:
        st.warning("No data matches the selected filters.")
        return

    filtered["date"] = filtered["transaction_date"].dt.floor("D")
    summary_daily = filtered.groupby("date", as_index=False).agg(revenue_amount=("amount", "sum"), transactions=("transaction_id", "count"))
    summary_daily = summary_daily.sort_values("date")

    summary_weekly = filtered.set_index("transaction_date").resample("W")[["amount"]].sum().reset_index()
    summary_weekly = summary_weekly.rename(columns={"amount": "revenue_amount", "transaction_date": "date"})
    summary_weekly["date"] = summary_weekly["date"].dt.strftime("%Y-%m-%d")

    summary_monthly = filtered.set_index("transaction_date").resample("ME")[["amount"]].sum().reset_index()
    summary_monthly = summary_monthly.rename(columns={"amount": "revenue_amount", "transaction_date": "date"})
    summary_monthly["date"] = summary_monthly["date"].dt.strftime("%Y-%m")

    summary_quarterly = filtered.set_index("transaction_date").resample("QE")[["amount"]].sum().reset_index()
    summary_quarterly = summary_quarterly.rename(columns={"amount": "revenue_amount", "transaction_date": "date"})
    summary_quarterly["date"] = summary_quarterly["date"].dt.to_period("Q").astype(str)

    summary_yearly = filtered.set_index("transaction_date").resample("YE")[["amount"]].sum().reset_index()
    summary_yearly = summary_yearly.rename(columns={"amount": "revenue_amount", "transaction_date": "date"})
    summary_yearly["date"] = summary_yearly["date"].dt.year.astype(str)

    tabs = st.tabs(["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"])
    with tabs[0]:
        fig = px.line(summary_daily, x="date", y="revenue_amount", markers=True, title="Daily Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Daily Revenue", f"${summary_daily['revenue_amount'].sum():,.2f}")
    with tabs[1]:
        fig = px.line(summary_weekly, x="date", y="revenue_amount", markers=True, title="Weekly Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Weekly Revenue", f"${summary_weekly['revenue_amount'].sum():,.2f}")
    with tabs[2]:
        fig = px.line(summary_monthly, x="date", y="revenue_amount", markers=True, title="Monthly Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Monthly Revenue", f"${summary_monthly['revenue_amount'].sum():,.2f}")
    with tabs[3]:
        fig = px.line(summary_quarterly, x="date", y="revenue_amount", markers=True, title="Quarterly Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Quarterly Revenue", f"${summary_quarterly['revenue_amount'].sum():,.2f}")
    with tabs[4]:
        fig = px.line(summary_yearly, x="date", y="revenue_amount", markers=True, title="Yearly Revenue")
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Yearly Revenue", f"${summary_yearly['revenue_amount'].sum():,.2f}")

    csv_buffer = filtered[["transaction_id", "transaction_date", "company_name", "subscription_plan", "amount", "payment_status"]].copy()
    csv_buffer = csv_buffer.rename(columns={"transaction_date": "date"})
    csv_buffer["date"] = csv_buffer["date"].dt.strftime("%Y-%m-%d")
    st.download_button(
        label="Download filtered CSV",
        data=csv_buffer.to_csv(index=False).encode("utf-8"),
        file_name="revenue_filtered_data.csv",
        mime="text/csv",
        use_container_width=True,
    )
