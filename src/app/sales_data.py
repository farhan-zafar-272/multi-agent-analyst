"""Create a small sample sales database for the Analyst tool."""

import sqlite3
from pathlib import Path

SAMPLE_SALES = [
    ("North", "Laptop", 3, 1200.0),
    ("North", "Phone", 5, 600.0),
    ("South", "Laptop", 2, 1200.0),
    ("South", "Tablet", 4, 350.0),
    ("East", "Phone", 1, 600.0),
]


def create_sales_db(path: str | Path) -> Path:
    """Create the sales table and fill it with sample rows."""
    db_path = Path(path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        connection.execute("DROP TABLE IF EXISTS sales")
        connection.execute(
            "CREATE TABLE sales (region TEXT, product TEXT, quantity INTEGER, unit_price REAL)"
        )
        connection.executemany("INSERT INTO sales VALUES (?, ?, ?, ?)", SAMPLE_SALES)
    return db_path