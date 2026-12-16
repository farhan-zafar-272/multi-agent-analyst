"""Report agent: turn findings into a Markdown report, using only the findings."""

from app.analyst import Finding
from app.llm import ask_llm

REPORT_SYSTEM_PROMPT = (
    "You write a short Markdown report. Use ONLY the facts in the findings. "
    "Do not add numbers, products or claims that are not in the findings. "
    "If a finding failed, say so."
)


def format_finding(finding: Finding) -> str:
    """Show one finding as plain text, so the model sees exactly what we have."""
    if finding.status != "ok":
        return f"Question: {finding.question}\nStatus: failed ({finding.error})"
    rows = "\n".join(str(row) for row in finding.rows)
    return (
        f"Question: {finding.question}\n"
        f"SQL: {finding.sql}\n"
        f"Rows:\n{rows}"
    )


def write_report(findings: list[Finding]) -> str:
    """Ask the LLM for a Markdown report built only from the findings."""
    if not findings:
        raise ValueError("at least one finding is required")
    body = "\n\n".join(format_finding(f) for f in findings)
    prompt = f"Findings:\n\n{body}\n\nWrite the report."
    return ask_llm(prompt, system=REPORT_SYSTEM_PROMPT, max_completion_tokens=2000).strip()