"""Tests for the read-only SQL tool."""

import sqlite3
from pathlib import Path

import pytest

from app.sql_tool import is_safe_select, run_sql


@pytest.fixture
def sales_db(tmp_path: Path) -> Path:
    path = tmp_path / "sales.db"
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE sales (region TEXT, amount REAL)")
        connection.execute("INSERT INTO sales VALUES ('North', 100.0), ('South', 50.0)")
    return path


def test_select_is_allowed(sales_db: Path) -> None:
    rows = run_sql("SELECT region FROM sales ORDER BY region", sales_db)

    assert rows == [("North",), ("South",)]


def test_delete_is_rejected(sales_db: Path) -> None:
    with pytest.raises(ValueError):
        run_sql("DELETE FROM sales", sales_db)


def test_multiple_statements_are_rejected() -> None:
    assert is_safe_select("SELECT 1; DROP TABLE sales") is False


def test_write_is_blocked_by_read_only_mode(sales_db: Path) -> None:
    # Bypasses the text check on purpose: the database itself must refuse.
    with pytest.raises(sqlite3.Error):
        with sqlite3.connect(f"file:{sales_db.as_posix()}?mode=ro", uri=True) as connection:
            connection.execute("INSERT INTO sales VALUES ('East', 1)")