"""Run the SQL cost-driver analysis with DuckDB.

Splits sql/cost_driver_analysis.sql on its `-- name:` markers, executes
each query, prints the result, and writes one CSV per query to outputs/.
"""

import re
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL_FILE = ROOT / "sql" / "cost_driver_analysis.sql"
OUT = ROOT / "outputs"


def split_queries(sql_text: str) -> dict[str, str]:
    """Return {query_name: sql} using `-- name:` markers."""
    queries: dict[str, str] = {}
    blocks = re.split(r"^-- name:\s*(\w+)\s*$", sql_text, flags=re.M)
    # blocks: [prefix, name1, sql1, name2, sql2, ...]
    for name, body in zip(blocks[1::2], blocks[2::2]):
        # keep everything up to the terminating semicolon
        queries[name] = body.strip().rstrip(";")
    return queries


def main() -> None:
    OUT.mkdir(exist_ok=True)
    con = duckdb.connect()
    con.execute(f"SET file_search_path = '{ROOT.as_posix()}'")

    for name, sql in split_queries(SQL_FILE.read_text(encoding="utf-8")).items():
        df = con.execute(sql).df()
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(f"\n=== {name} ===")
        print(df.to_string(index=False))


if __name__ == "__main__":
    main()
