from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

from pages_logic.dashboard import render_dashboard
from pages_logic.revenue_dashboard import render_revenue_dashboard
from pages_logic.revenue_trends import render_revenue_trends
from pages_logic.subscription_analysis import render_subscription_analysis
from pages_logic.transcation_details import render_transaction_details
from utils.data_manager import generate_sample_data, load_data, refresh_data


st.set_page_config(page_title="PlaceMux Revenue Dashboard", page_icon="📈", layout="wide")


@st.cache_data(show_spinner=False)
def get_data() -> dict[str, Any]:
    return load_data()


def main() -> None:
    st.title("PlaceMux Phase 2 · Week 3 · Revenue Dashboard")
    st.markdown("A modular, production-style analytics experience for revenue, subscriptions, and transactions.")

    with st.sidebar:
        st.header("Navigation")
        page = st.radio(
            "Choose a view",
            ["Executive Dashboard", "Revenue Dashboard", "Revenue Trends", "Subscription Analysis", "Transaction Details"],
        )

        st.divider()
        st.subheader("Data Controls")
        if st.button("Refresh Dashboard", use_container_width=True):
            st.cache_data.clear()
            data = refresh_data()
            st.session_state["data"] = data
            st.success("Dashboard refreshed with fresh sample data.")

        if st.button("Generate New Sample Data", use_container_width=True):
            st.cache_data.clear()
            data = generate_sample_data()
            st.session_state["data"] = data
            st.success("New sample data generated successfully.")

        st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if "data" not in st.session_state:
        st.session_state["data"] = get_data()

    data = st.session_state["data"]

    try:
        if page == "Executive Dashboard":
            render_dashboard(data)
        elif page == "Revenue Dashboard":
            render_revenue_dashboard(data)
        elif page == "Revenue Trends":
            render_revenue_trends(data)
        elif page == "Subscription Analysis":
            render_subscription_analysis(data)
        else:
            render_transaction_details(data)
    except Exception as exc:
        st.error(f"An unexpected error occurred: {exc}")


if __name__ == "__main__":
    main()
