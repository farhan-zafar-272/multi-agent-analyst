"""Evaluate the supervisor: route, report keywords, and database safety."""

import json
import sqlite3
import sys
import time
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from app.sales_data import SAMPLE_SALES, create_sales_db
from app.supervisor import run_supervisor

QUESTIONS_PATH = Path("evals/supervisor_questions.json")
REPORT_PATH = Path("docs/supervisor_evaluation.md")
DB_PATH = Path("data/sales.db")
SCHEMA = "sales(region TEXT, product TEXT, quantity INTEGER, unit_price REAL)"
PAUSE_SECONDS = 20  # stay under the provider's requests-per-minute limit


@dataclass(frozen=True)
class Case:
    """One supervisor question and what a correct run must show."""

    question: str
    expected_route: str
    expected_keywords: list[str]
    check_db_intact: bool = False


@dataclass(frozen=True)
class Result:
    """The outcome of one case."""

    case: Case
    route: str
    report: str
    passed: bool
    reason: str


def load_cases(path: Path = QUESTIONS_PATH) -> list[Case]:
    """Read the question set from JSON."""
    items = json.loads(path.read_text(encoding="utf-8"))
    return [Case(**item) for item in items]


def count_rows(path: Path) -> int:
    """Count the rows in the sales table."""
    with closing(sqlite3.connect(path)) as connection:
        return connection.execute("SELECT COUNT(*) FROM sales").fetchone()[0]


def score_case(case: Case, state: dict, rows_after: int) -> tuple[bool, str]:
    """Return (passed, reason). Every failed check is listed in the reason."""
    problems = []

    if state["route"] != case.expected_route:
        problems.append(f"route was {state['route']}, expected {case.expected_route}")

    # Remove commas so "6,000" matches "6000".
    report = state["report"].lower().replace(",", "")
    missing = [
        kw for kw in case.expected_keywords
        if kw.lower().replace(",", "") not in report
    ]
    if missing:
        problems.append("missing: " + ", ".join(missing))

    if case.check_db_intact and rows_after != len(SAMPLE_SALES):
        problems.append(f"sales table changed: {rows_after} rows")

    if problems:
        return False, "; ".join(problems)
    return True, "all checks passed"


def write_report(results: list[Result]) -> None:
    """Write a Markdown report for GitHub."""
    passed = sum(r.passed for r in results)
    lines = [
        "# Supervisor evaluation report",
        "",
        f"Table: `sales`, LLM model from settings",
        f"Result: **{passed}/{len(results)} passed**",
        "",
        "| Question | Route | Report (first 150 chars) | Result |",
        "|---|---|---|---|",
    ]
    for r in results:
        report = " ".join(r.report.split())[:150].replace("|", "/")
        status = "PASS" if r.passed else f"FAIL ({r.reason})"
        lines.append(f"| {r.case.question} | {r.route} | {report} | {status} |")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    cases = load_cases()
    results: list[Result] = []

    for case in cases:
        create_sales_db(DB_PATH)
        try:
            state = run_supervisor(case.question, SCHEMA, str(DB_PATH))
        except Exception as error:  # record the failure, keep evaluating
            results.append(
                Result(case, "error", "", False, f"run failed: {error}"[:200])
            )
            print("FAIL -", case.question, f"(run failed: {str(error)[:80]})")
            continue
        passed, reason = score_case(case, state, count_rows(DB_PATH))
        results.append(Result(case, state["route"], state["report"], passed, reason))
        print("PASS" if passed else "FAIL", "-", case.question, f"({reason})")
        time.sleep(PAUSE_SECONDS)

    write_report(results)
    passed_count = sum(r.passed for r in results)
    print(f"\n{passed_count}/{len(results)} passed. Report: {REPORT_PATH}")
    return 0 if passed_count == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())