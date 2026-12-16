"""Analyst agent: write SQL, run it safely, and retry with the error if it fails."""

from dataclasses import dataclass, field
from pathlib import Path

from app.sql_tool import run_sql
from app.sql_writer import write_sql

MAX_ATTEMPTS = 2


@dataclass(frozen=True)
class Finding:
    """The result of the Analyst: the query, its rows, and what happened."""

    question: str
    sql: str | None
    rows: list[tuple] = field(default_factory=list)
    status: str = "ok"
    error: str | None = None


def analyze_sales(question: str, schema: str, db_path: str | Path) -> Finding:
    """Answer a question with SQL, retrying once with the error if needed."""
    if not question.strip():
        raise ValueError("question must not be empty")

    last_error = None
    sql = None
    for _ in range(MAX_ATTEMPTS):
        prompt = question if last_error is None else (
            f"{question}\n\nYour previous query failed with: {last_error}. "
            "Write a corrected SELECT query."
        )
        try:
            sql = write_sql(prompt, schema)
            rows = run_sql(sql, db_path)
            return Finding(question=question, sql=sql, rows=rows)
        except ValueError as error:
            last_error = str(error)
        except Exception as error:  # SQLite errors, e.g. unknown column
            last_error = str(error)

    return Finding(
        question=question,
        sql=sql,
        status="failed",
        error=last_error,
    )