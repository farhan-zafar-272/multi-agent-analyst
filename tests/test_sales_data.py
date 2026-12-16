"""Tests for the sample sales database, using run_sql as the Analyst would."""

from pathlib import Path

from app.sales_data import create_sales_db
from app.sql_tool import run_sql


def test_total_revenue_by_region(tmp_path: Path) -> None:
    db = create_sales_db(tmp_path / "sales.db")

    rows = run_sql(
        "SELECT region, SUM(quantity * unit_price) FROM sales GROUP BY region ORDER BY region",
        db,
    )

    assert rows[0] == ("East", 600.0)
    assert rows[1] == ("North", 6600.0)
    assert rows[2] == ("South", 3800.0)


def test_write_is_still_blocked_on_sample_db(tmp_path: Path) -> None:
    db = create_sales_db(tmp_path / "sales.db")

    try:
        run_sql("DELETE FROM sales", db)
    except ValueError:
        pass
    else:
        raise AssertionError("DELETE should be rejected")