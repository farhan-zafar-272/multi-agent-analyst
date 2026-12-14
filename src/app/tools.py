"""Decide which tool should answer a question, using a JSON answer from the LLM."""

import json
from typing import Literal

from pydantic import BaseModel, ValidationError

from app.llm import ask_llm

ToolName = Literal["search", "sql"]

SYSTEM_PROMPT = (
    "You choose one tool for a user question. "
    "Reply only with JSON: {\"tool\": \"search\" or \"sql\"}. "
    "Use \"search\" for questions about policy documents. "
    "Use \"sql\" for questions about sales data or numbers in a database."
)


class ToolChoice(BaseModel):
    """The tool the model decided to use."""

    tool: ToolName


def parse_tool_choice(text: str) -> ToolChoice:
    """Extract the JSON object from the answer and validate it."""
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("No JSON object found in the model answer")
    return ToolChoice.model_validate_json(text[start : end + 1])


def choose_tool(question: str) -> ToolName:
    """Ask the LLM which tool fits the question."""
    if not question.strip():
        raise ValueError("question must not be empty")
    answer = ask_llm(question, system=SYSTEM_PROMPT)
    return parse_tool_choice(answer).tool