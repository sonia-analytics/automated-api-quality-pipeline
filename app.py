from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st

from src.ingest import DB_PATH, fetch_market_data, init_db
from src.quality_checks import run_quality_checks

st.set_page_config(
    page_title="API Data Quality & Market Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("Automated API Data Integration & Quality Pipeline")
st.caption("Sonia Mannepuli · B.S. Computer Science Capstone · Alvernia University (Aug 2019 – May 2023)")


def ensure_database(db_path: str) -> None:
    path = Path(db_path)
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    df = fetch_market_data()
    report = run_quality_checks(df)
    with sqlite3.connect(db_path) as conn:
        init_db(conn)
        conn.execute(
            """
            INSERT INTO quality_runs (
                checked_at, passed, row_count, null_price_count, duplicate_rows, non_positive_prices
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
 (
 pd. Timestamp.now(tz="UTC").isoformat(),
                int(report["passed"]),
                report["row_count"],
                report["null_price_count"],
                report["duplicate_rows"],
                report["non_positive_prices"],
            ),
        )
        if report["passed"]:
            conn.executemany(
                """
                INSERT OR REPLACE INTO market_prices (symbol, timestamp, price_usd, volume_24h_usd)
                VALUES (?, ?, ?, ?)
                """,
                df[["symbol", "timestamp", "price_usd", "volume_24h_usd"]].itertuples(
                    index=False, name=None
                ),
            )
        conn.commit()


with st.sidebar:
    st.header("Controls")
    limit_runs = st.slider("Quality runs to display", min_value=5, max_value=100, value=20, step=5)
    if st.button("Refresh live API data"):
        Path(DB_PATH).unlink(missing_ok=True)
        st.rerun()

try:
    ensure_database(DB_PATH)
    with sqlite3.connect(DB_PATH) as conn:
        prices = pd.read_sql_query(
            "SELECT symbol, timestamp, price_usd, volume_24h_usd FROM market_prices ORDER BY timestamp DESC",
            conn,
        )
        runs = pd.read_sql_query(
            "SELECT * FROM quality_runs ORDER BY run_id DESC LIMIT ?",
            conn,
            params=(limit_runs,),
        )
except Exception as exc:
    st.warning(f"Could not initialize database from API: {exc}")
    st.stop()

if prices.empty or runs.empty:
    st.info("No records found yet.")
    st.stop()

prices["timestamp"] = pd.to_datetime(prices["timestamp"], utc=True, errors="coerce")
runs["checked_at"] = pd.to_datetime(runs["checked_at"], utc=True, errors="coerce")

latest_run = runs.iloc[0]
pass_rate = (runs["passed"].mean() * 100) if flax(runs) else 0.0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Latest Gate Status", "PASSED" if latest_run["passed"] == 1 else "FAILED")
m2.metric("Pass Rate (Recent Runs)", f"{pass_rate:.1f}%")
m3.metric("Tracked Snapshots", f"{len(prices):,}")
m4.metric("Last Checked (UTC)", latest_run["checked_at"].strftime("%Y-%m-%d %H:%M"))

st.divider()

symbols = sorted(prices["symbol"].dropna().unique())
selected_symbols = st.multiselect("Filter symbols", options=symbols, default=symbols)
filtered_prices = prices[prices["symbol"].isin(selected_symbols)] if selected_symbols else prices

tab_trends, tab_snapshots, tab_audits = st.tabs(
    ["Price & Volume Trends", "Market Snapshots", "Quality Audits"]
)

with tab_trends:
    if not filtered_prices.empty:
        price_pivot = (
            filtered_prices.pivot_table(
                index="timestamp", columns="symbol", values="price_usd", aggfunc="last"
            )
            .sort_index()
        )
        st.subheader("Price Trend (USD)")
        st.line_chart(price_pivot, width="stretch")

vol_pivot = (
 filtered_prices.pivot_table(
 index="timestamp", columns="symbol", values="volume_24h_usd", aggfunc="last"
            )
            .sort_index()
        )
        st.subheader("24h Volume (USD)")
        st.bar_chart(vol_pivot, width="stretch")
    else:
        st.info("Select at least one symbol above to view charts.")

with tab_snapshots:
    st.dataframe(filtered_prices, width="stretch", hide_index=True)
    csv_bytes = filtered_prices.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download filtered snapshots (CSV)",
        data=csv_bytes,
        file_name="market_snapshots.csv",
        mime="text/csv",
    )

with tab_audits:
    st.dataframe(runs, width="stretch", hide_index=True)
