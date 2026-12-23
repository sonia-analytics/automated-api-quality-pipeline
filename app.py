import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "data/pipeline.db"
st.set_page_config(page_title="API Data Quality & Market Dashboard", layout="wide")
st.title("Automated API Data Integration & Quality Pipeline")

try:
    with sqlite3.connect(DB_PATH) as conn:
        prices = pd.read_sql_query("SELECT * FROM market_prices ORDER BY timestamp DESC", conn)
        runs = pd.read_sql_query("SELECT * FROM quality_runs ORDER BY run_id DESC LIMIT 20", conn)
except Exception as exc:
    st.warning(f"Database not initialized yet. Run `python -m src.ingest` first. ({exc})")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Latest Market Snapshots")
    st.dataframe(prices, use_container_width=True)
with col2:
    st.subheader("Recent Quality Check Runs")
    st.dataframe(runs, use_container_width=True)

if not prices.empty:
    symbols = sorted(prices["symbol"].unique())
    selected = st.multiselect("Filter symbols", symbols, default=symbols)
    filtered = prices[prices["symbol"].isin(selected)]
    pivot = filtered.pivot(index="timestamp", columns="symbol", values="price_usd")
    st.line_chart(pivot)
