"""Parse and validate structured output from an LLM."""

import logging

from pydantic import BaseModel, Field

from app.llm import ask_llm

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You return only a JSON object, with no extra words and no markdown. "
    'The object has the keys "name" (text) and "age" (an integer from 0 to 120).'
)


class StructuredOutputError(Exception):
    """Raised when the model never returns a valid answer."""


class Person(BaseModel):
    """A person described by the model."""

    name: str = Field(min_length=1)
    age: int = Field(ge=0, le=120)


def extract_json(text: str) -> str:
    """Return the JSON object inside text, ignoring words or fences around it."""
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("No JSON object found in the model answer")
    return text[start : end + 1]


def parse_person(text: str) -> Person:
    """Turn a model answer into a validated Person."""
    return Person.model_validate_json(extract_json(text))


def ask_person(question: str, max_attempts: int = 3) -> Person:
    """Ask the model for a Person, retrying when the answer is invalid."""
    prompt = question
    last_error = "unknown error"

    for attempt in range(1, max_attempts + 1):
        answer = ask_llm(prompt, system=SYSTEM_PROMPT)
        try:
            return parse_person(answer)
        except ValueError as error:
            last_error = str(error).splitlines()[0]
            logger.warning(
                "Attempt %s/%s failed: %s", attempt, max_attempts, last_error
            )
            prompt = (
                f"{question}\n\n"
                f"Your previous answer was invalid ({last_error}). "
                "Return only the JSON object."
            )

    raise StructuredOutputError(
        f"No valid answer after {max_attempts} attempts: {last_error}"
    )