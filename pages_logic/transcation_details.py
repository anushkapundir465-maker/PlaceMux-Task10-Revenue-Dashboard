from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st


def render_transaction_details(data: dict[str, Any]) -> None:
    st.header("Transaction Details")
    st.caption("Search and filter the complete transaction history.")

    transactions = data["transactions"].copy()
    if transactions.empty:
        st.info("No transaction data is available yet.")
        return

    transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"], errors="coerce")
    transactions = transactions.dropna(subset=["transaction_date"])

    if transactions.empty:
        st.warning("No valid transaction rows were found.")
        return

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        company_filter = st.selectbox("Company", ["All"] + sorted(transactions["company_name"].dropna().astype(str).unique().tolist()))
    with col2:
        plan_filter = st.selectbox("Plan", ["All"] + sorted(transactions["subscription_plan"].dropna().astype(str).unique().tolist()))
    with col3:
        payment_filter = st.selectbox("Payment Status", ["All"] + sorted(transactions["payment_status"].dropna().astype(str).unique().tolist()))
    with col4:
        date_filter = st.date_input("Date", value=(transactions["transaction_date"].min().date(), transactions["transaction_date"].max().date()))

    filtered = transactions.copy()
    if company_filter != "All":
        filtered = filtered[filtered["company_name"].astype(str) == company_filter]
    if plan_filter != "All":
        filtered = filtered[filtered["subscription_plan"].astype(str) == plan_filter]
    if payment_filter != "All":
        filtered = filtered[filtered["payment_status"].astype(str) == payment_filter]
    start_date, end_date = date_filter
    filtered = filtered[(filtered["transaction_date"].dt.date >= start_date) & (filtered["transaction_date"].dt.date <= end_date)]

    search = st.text_input("Search transactions")
    if search:
        search_mask = filtered.astype(str).apply(lambda row: search.lower() in " ".join(row).lower(), axis=1)
        filtered = filtered[search_mask]

    st.dataframe(filtered[["transaction_id", "transaction_date", "company_name", "subscription_plan", "amount", "payment_status"]].sort_values("transaction_date"), use_container_width=True)
