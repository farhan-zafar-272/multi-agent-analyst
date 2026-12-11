"""Ask the LLM a question from the command line."""

import sys

from app.config import settings
from app.llm import LLMError, ask_llm
from app.logging_config import setup_logging


def main() -> None:
    setup_logging(settings.log_level)
    question = " ".join(sys.argv[1:]) or "Explain what a token is in one sentence."
    try:
        print(ask_llm(question))
    except LLMError as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()