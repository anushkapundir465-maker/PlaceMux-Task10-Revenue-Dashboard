from __future__ import annotations

import random
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


@st.cache_data(show_spinner=False)
def load_data(force_refresh: bool = False) -> dict[str, pd.DataFrame]:
    try:
        data = {
            "companies": load_or_generate_companies(),
            "revenue": load_or_generate_revenue(),
            "subscriptions": load_or_generate_subscriptions(),
            "transactions": load_or_generate_transactions(),
            "users": load_or_generate_users(),
        }
        if force_refresh:
            st.cache_data.clear()
        return data
    except Exception as exc:
        st.error(f"Data loading error: {exc}")
        return generate_sample_data()


@st.cache_data(show_spinner=False)
def load_or_generate_companies() -> pd.DataFrame:
    path = DATA_DIR / "companies.csv"
    if path.exists() and path.stat().st_size > 0:
        return sanitize_dataframe(pd.read_csv(path))
    return generate_sample_data()["companies"]


@st.cache_data(show_spinner=False)
def load_or_generate_revenue() -> pd.DataFrame:
    path = DATA_DIR / "revenue.csv"
    if path.exists() and path.stat().st_size > 0:
        return sanitize_dataframe(pd.read_csv(path))
    return generate_sample_data()["revenue"]


@st.cache_data(show_spinner=False)
def load_or_generate_subscriptions() -> pd.DataFrame:
    path = DATA_DIR / "subscriptions.csv"
    if path.exists() and path.stat().st_size > 0:
        return sanitize_dataframe(pd.read_csv(path))
    return generate_sample_data()["subscriptions"]


@st.cache_data(show_spinner=False)
def load_or_generate_transactions() -> pd.DataFrame:
    path = DATA_DIR / "transactions.csv"
    if path.exists() and path.stat().st_size > 0:
        return sanitize_dataframe(pd.read_csv(path))
    return generate_sample_data()["transactions"]


@st.cache_data(show_spinner=False)
def load_or_generate_users() -> pd.DataFrame:
    path = DATA_DIR / "users.csv"
    if path.exists() and path.stat().st_size > 0:
        return sanitize_dataframe(pd.read_csv(path))
    return generate_sample_data()["users"]


@st.cache_data(show_spinner=False)
def generate_sample_data() -> dict[str, pd.DataFrame]:
    random.seed(42)
    np.random.seed(42)

    companies = pd.DataFrame(
        {
            "company_id": [f"C{i:03d}" for i in range(1, 11)],
            "company_name": [
                "Northwind Analytics",
                "BluePeak Labs",
                "Summit Retail",
                "Atlas Finance",
                "Evergreen Health",
                "Nova Logistics",
                "Crestline Media",
                "Pioneer Energy",
                "Lumen Systems",
                "Bright Harbor",
            ],
            "industry": ["Analytics", "Biotech", "Retail", "Finance", "Health", "Logistics", "Media", "Energy", "Software", "Consulting"],
        }
    )

    subscription_plans = ["Free", "Basic", "Premium", "Enterprise"]
    users = []
    for i in range(1, 1001):
        users.append(
            {
                "user_id": f"U{i:04d}",
                "company_id": companies.loc[i % len(companies), "company_id"],
                "company_name": companies.loc[i % len(companies), "company_name"],
                "subscription_plan": random.choice(subscription_plans),
                "created_at": pd.Timestamp("2023-01-01") + pd.to_timedelta(np.random.randint(0, 1100), unit="D"),
                "is_active": random.choice([True, False]),
            }
        )
    users_df = pd.DataFrame(users)

    transactions = []
    for i in range(1, 5001):
        company = companies.iloc[i % len(companies)]
        plan = random.choice(subscription_plans)
        amount = round(float(np.random.normal(180, 60)), 2)
        if plan == "Premium":
            amount = round(amount * 1.45, 2)
        elif plan == "Enterprise":
            amount = round(amount * 2.2, 2)
        elif plan == "Free":
            amount = round(amount * 0.6, 2)
        transactions.append(
            {
                "transaction_id": f"T{i:05d}",
                "user_id": f"U{random.randint(1, 1000):04d}",
                "company_name": company["company_name"],
                "subscription_plan": plan,
                "amount": max(10.0, amount),
                "payment_status": random.choice(["Paid", "Pending", "Failed"]),
                "transaction_date": pd.Timestamp("2023-01-01") + pd.to_timedelta(np.random.randint(0, 1200), unit="D"),
            }
        )
    transactions_df = pd.DataFrame(transactions)

    revenue = []
    for month in range(1, 13):
        revenue.append(
            {
                "month": f"2024-{month:02d}",
                "revenue_amount": round(float(np.random.uniform(18000, 32000)), 2),
                "transaction_count": int(np.random.randint(350, 900)),
            }
        )
    revenue_df = pd.DataFrame(revenue)

    subscriptions = pd.DataFrame(
        {
            "plan_name": subscription_plans,
            "monthly_fee": [0.0, 19.0, 49.0, 99.0],
            "features": ["Basic access", "Analytics", "Priority support", "Enterprise controls"],
        }
    )

    save_sample_data(companies, revenue_df, subscriptions, transactions_df, users_df)
    return {"companies": companies, "revenue": revenue_df, "subscriptions": subscriptions, "transactions": transactions_df, "users": users_df}


def save_sample_data(companies: pd.DataFrame, revenue: pd.DataFrame, subscriptions: pd.DataFrame, transactions: pd.DataFrame, users: pd.DataFrame) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    companies.to_csv(DATA_DIR / "companies.csv", index=False)
    revenue.to_csv(DATA_DIR / "revenue.csv", index=False)
    subscriptions.to_csv(DATA_DIR / "subscriptions.csv", index=False)
    transactions.to_csv(DATA_DIR / "transactions.csv", index=False)
    users.to_csv(DATA_DIR / "users.csv", index=False)


def sanitize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.copy()
    for column in df.columns:
        if df[column].dtype == object:
            df[column] = df[column].astype(str).str.strip()
            df[column] = df[column].replace({"nan": np.nan, "None": np.nan, "": np.nan})
    try:
        df = df.drop_duplicates()
    except Exception:
        pass
    for column in df.columns:
        if df[column].dtype == object:
            df[column] = df[column].replace({np.nan: None})
    return df


def refresh_data() -> dict[str, pd.DataFrame]:
    st.cache_data.clear()
    return generate_sample_data()
