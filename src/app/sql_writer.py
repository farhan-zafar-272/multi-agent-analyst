"""Ask the LLM to write one SQL query, given only the table schema."""

from pydantic import BaseModel, Field

from app.llm import ask_llm

SQL_SYSTEM_PROMPT = (
    "You write one SQLite SELECT query that answers the user's question. "
    "Use only the tables and columns in the schema. "
    'Reply only with JSON: {"sql": "SELECT ..."}.'
)


class SqlAnswer(BaseModel):
    """The SQL query the model wrote."""

    sql: str = Field(min_length=1)


def parse_sql_answer(text: str) -> str:
    """Extract the JSON object from the answer and return the SQL text."""
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("No JSON object found in the model answer")
    return SqlAnswer.model_validate_json(text[start : end + 1]).sql


def write_sql(question: str, schema: str) -> str:
    """Ask the LLM for one SQL query that answers the question."""
    if not question.strip():
        raise ValueError("question must not be empty")
    prompt = f"Schema:\n{schema}\n\nQuestion: {question}"
    return parse_sql_answer(ask_llm(prompt, system=SQL_SYSTEM_PROMPT))