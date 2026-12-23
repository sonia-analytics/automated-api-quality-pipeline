import sqlite3
from datetime import datetime, timezone
import pandas as pd
import requests
from src.quality_checks import run_quality_checks

API_URL = "https://api.coingecko.com/api/v3/simple/price"
PARAMS = {
    "ids": "bitcoin,ethereum,solana",
    "vs_currencies": "usd",
    "include_24hr_vol": "true",
}
DB_PATH = "data/pipeline.db"


def  fetch_market_data() -> pd. DataFrame:
    resp = requests.get(API_URL, params=PARAMS, timeout=15)
 resp.raise_for_status()
 payload = resp.json()
 now_iso = datetime.now(timezone.utc).isoformat()

rows = [
 { "symbol": symbol,
            "timestamp": now_iso,
            "price_usd": float(values["usd"]),
            "volume_24h_usd": float(values.get("usd_24h_vol") or 0.0),
        }
        for symbol, values in payload.items()
    ]
    return pd. DataFrame(rows) def init_db(conn: sqlite3. Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS market_prices (
            symbol TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            price_usd REAL NOT NULL,
            volume_24h_usd REAL NOT NULL,
            PRIMARY KEY (symbol, timestamp)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS quality_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            checked_at TEXT NOT NULL,
            passed INTEGER NOT NULL,
            row_count INTEGER NOT NULL,
            null_price_count INTEGER NOT NULL,
            duplicate_rows INTEGER NOT NULL,
            non_positive_prices INTEGER NOT NULL
        )
        """
    )
    conn.commit()


def main() -> None:
    df = fetch_market_data()
    report = run_quality_checks(df)

    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        conn.execute(
            """
            INSERT INTO quality_runs (
                checked_at, passed, row_count, null_price_count, duplicate_rows, non_positive_prices
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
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
                    index=False, name=None ),
 )
 conn.commit()

print("Quality check result:", report)


if __name__ == "__main__":
    main()
