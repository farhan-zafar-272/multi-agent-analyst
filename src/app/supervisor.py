"""Supervisor: a LangGraph that routes a question to one agent, then writes a report."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.analyst import Finding, analyze_sales
from app.report import write_report
from app.search_docs import search_documents
from app.tools import choose_tool


class AgentState(TypedDict):
    question: str
    schema: str
    db_path: str
    route: str
    findings: list[Finding]
    report: str


def route_question(state: AgentState) -> dict:
    """Pick the agent. A routing failure ends the graph with a clear report."""
    try:
        return {"route": choose_tool(state["question"])}
    except Exception as error:  # boundary: any LLM or parse failure stops here
        return {"route": "error", "report": f"Routing failed: {error}"}


def run_researcher(state: AgentState) -> dict:
    passages = search_documents(state["question"])
    rows = [(p.source, p.page_number, p.text) for p in passages]
    return {"findings": [Finding(question=state["question"], sql=None, rows=rows)]}


def run_analyst(state: AgentState) -> dict:
    finding = analyze_sales(state["question"], state["schema"], state["db_path"])
    return {"findings": [finding]}


def write_final_report(state: AgentState) -> dict:
    return {"report": write_report(state["findings"])}


def pick_agent(state: AgentState) -> str:
    if state["route"] in ("search", "sql"):
        return state["route"]
    return "end"


builder = StateGraph(AgentState)
builder.add_node("route", route_question)
builder.add_node("researcher", run_researcher)
builder.add_node("analyst", run_analyst)
builder.add_node("report", write_final_report)

builder.add_edge(START, "route")
builder.add_conditional_edges(
    "route",
    pick_agent,
    {"search": "researcher", "sql": "analyst", "end": END},
)
builder.add_edge("researcher", "report")
builder.add_edge("analyst", "report")
builder.add_edge("report", END)

graph = builder.compile()


def run_supervisor(question: str, schema: str, db_path: str) -> AgentState:
    """Run the whole graph for one question and return the final state."""
    if not question.strip():
        raise ValueError("question must not be empty")
    return graph.invoke(
        {
            "question": question,
            "schema": schema,
            "db_path": db_path,
            "route": "",
            "findings": [],
            "report": "",
        }
    )