"""Run read-only SQL queries against a SQLite database."""

import sqlite3
from contextlib import closing
from pathlib import Path


def is_safe_select(query: str) -> bool:
    """Allow only a single SELECT statement."""
    text = query.strip().rstrip(";").strip()
    if ";" in text:
        return False
    return text.lower().startswith("select")


def run_sql(query: str, db_path: str | Path) -> list[tuple]:
    """Run a SELECT query on a read-only database and return the rows."""
    if not is_safe_select(query):
        raise ValueError("Only a single SELECT statement is allowed")

    uri = f"file:{Path(db_path).as_posix()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        return connection.execute(query).fetchall()