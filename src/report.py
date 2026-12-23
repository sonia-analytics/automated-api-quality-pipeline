import sqlite3
import pandas as pd

DB_PATH = "data/pipeline.db"


def get_quality_summary(db_path: str = DB_PATH) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            "SELECT * FROM quality_runs ORDER BY run_id DESC LIMIT 20",
            conn,
        )


def print_report(db_path: str = DB_PATH) -> None:
    df = get_quality_summary(db_path)
    if df.empty:
        print("No quality runs recorded yet.")
        return
    print(df.to_string(index=False))


if __name__ == "__main__":
    print_report()
