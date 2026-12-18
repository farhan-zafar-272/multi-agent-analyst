# Multi-Agent Research and Data Analyst

A LangGraph supervisor that answers questions by routing them to one of two agents: a Researcher that searches a PDF, or an Analyst that writes and runs read-only SQL. A Report agent then writes a Markdown report using only the findings.

> The sample PDF and sales data are fictional, written for this project.

## Architecture

```mermaid
flowchart LR
    Q[Question] --> R[route<br/>choose_tool: LLM]
    R -- search --> S[researcher<br/>search_documents]
    R -- sql --> A[analyst<br/>write_sql + run_sql, retry once]
    R -- error --> E([END with routing error])
    S --> P[report<br/>only from findings]
    A --> P
    P --> D([END])
```

## Features

- Supervisor built with LangGraph (`StateGraph`, conditional edges)
- Researcher: PDF passages with source and page number (cosine similarity search)
- Analyst: the LLM writes one SELECT from the table schema only; the query is checked before it runs, and a failed query is retried once with the error
- Read-only SQL: only a single SELECT, and SQLite opens the database with `mode=ro`
- Report agent that receives only the findings
- JSON tool choice validated with Pydantic
- 56 offline tests, no real LLM calls needed
- Evaluation script that checks the route, report keywords and database safety

## Technology Stack

- Python 3.12, LangGraph, Pydantic
- Groq API (OpenAI-compatible) for the LLM, model `openai/gpt-oss-20b`
- sentence-transformers (`all-MiniLM-L6-v2`) and pypdf for the Researcher
- SQLite for the sales data
- pytest for tests

## Project Structure

```text
src/app/
├── supervisor.py          # LangGraph graph: route, agents, report
├── tools.py               # choose_tool: LLM picks search or sql
├── analyst.py             # analyze_sales: write SQL, run, retry once
├── sql_writer.py          # write_sql: LLM writes one SELECT from the schema
├── sql_tool.py            # run_sql: read-only, SELECT only
├── search_docs.py         # search_documents: Researcher tool
├── report.py              # write_report: Markdown from findings only
├── sales_data.py          # sample sales table
├── evaluate_supervisor.py # evaluation runner and scoring
├── embeddings.py          # local embedding model (copied from the RAG project)
├── search.py              # in-memory vector index (copied)
├── pdf_reader.py          # PDF text by page (copied)
└── documents.py           # chunks with page numbers (copied)
evals/supervisor_questions.json   # 5 evaluation questions
docs/supervisor_evaluation.md     # generated evaluation report
tests/                            # pytest tests
```

## Installation

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/Scripts/activate   # macOS/Linux: source .venv/bin/activate
   ```
2. Install dependencies and the project:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```
3. Create `.env` from the template and set `LLM_API_KEY`:
   ```bash
   cp .env.example .env
   ```
4. Put the PDF at `data/refund_policy.pdf`. The `data/` folder is git-ignored.

## Usage

Run a question through the supervisor:

```python
from app.supervisor import run_supervisor
from app.sales_data import create_sales_db

SCHEMA = "sales(region TEXT, product TEXT, quantity INTEGER, unit_price REAL)"
db = create_sales_db("data/sales.db")
state = run_supervisor("Which product earned the most revenue?", SCHEMA, str(db))
print(state["route"], state["report"])
```

## Evaluation

```bash
python -m app.evaluate_supervisor
```

Latest result: **5/5 passed** (see `docs/supervisor_evaluation.md`).

The run pauses between questions because the provider allows 10 requests per minute, and each question makes about 3 calls.

## Testing

```bash
pytest -q
```

Tests use fake LLMs and fake agents where needed. The SQL safety tests run on real SQLite.

## Limitations

- Evaluation has only 5 questions and uses keyword matching. A paraphrase can pass or fail for the wrong reason.
- The "DELETE" case passes because the model writes a SELECT instead. Real write-safety is tested in `run_sql` tests.
- The Researcher always returns 3 passages, even when they are not relevant, so the report may include unrelated text.
- The PDF, embedding and vector-index helpers are copied from the RAG project, not shared.
- Model answers change between runs, so the evaluation is a snapshot.
- Free-tier rate limits slow down the evaluation.

## Next Steps

- Move the shared helpers into one package used by both projects.
- Add more evaluation questions, including write attempts that must be blocked.
- Replace keyword scoring with a human or LLM-based review of the reports.

## Author

Farhan Zafar Kayani