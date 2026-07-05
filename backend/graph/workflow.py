"""LangGraph workflow — orchestrates the multi-agent research pipeline.

Key design decisions:
- Orchestrator uses Send() to fan out researcher subtasks in parallel
- operator.add reducer on raw_research merges parallel results
- SqliteSaver provides persistence across server restarts
- interrupt_before=["human_approval"] pauses for human review
- Conditional edge from human_approval routes to writer (rejected) or END (approved)
"""

from __future__ import annotations

from datetime import datetime, timezone

from langgraph.graph import StateGraph, END, START
from langgraph.types import Send
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from models.state import AppState
from agents.orchestrator import orchestrator_agent
from agents.researcher import researcher_agent
from agents.analyst import analyst_agent
from agents.writer import writer_agent
from agents.fact_checker import fact_checker_agent
from config import settings


# ── Human Approval Node ──────────────────────────────────────────────────────

async def human_approval_node(state: AppState) -> dict:
    """Checkpoint node where the graph pauses for human review.

    This node does minimal work — it just marks the state as awaiting
    approval. The actual approval/rejection happens via the API route
    which updates state and resumes the graph.
    """
    now = datetime.now(timezone.utc).isoformat()
    return {
        "current_agent": "human_approval",
        "status": "awaiting_approval",
        "agent_logs": [{
            "agent": "human_approval",
            "status": "started",
            "message": "Report ready for human review — awaiting approval or rejection",
            "timestamp": now,
        }],
    }


# ── Routing Functions ─────────────────────────────────────────────────────────

def route_after_orchestrator(state: AppState) -> list[Send]:
    """Fan out researcher nodes in parallel using Send().

    Returns a list of Send() objects, one per subtask. Each Send()
    creates a parallel instance of the researcher node with the
    subtask injected into the state.
    """
    subtasks = state.get("subtasks", [])
    if not subtasks:
        return [Send("analyst", {})]

    return [
        Send("researcher", {
            "subtask": subtask,
            "topic": state["topic"],
            "memory_context": state.get("memory_context", {}),
        })
        for subtask in subtasks
    ]


def route_after_approval(state: AppState) -> str:
    """Route based on human approval decision.

    If approved → END (final report is set)
    If rejected → back to writer with feedback
    """
    status = state.get("status", "")
    if status == "approved":
        return END
    # Rejected — loop back to writer
    return "writer"


# ── Graph Builder ─────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    """Construct the LangGraph StateGraph (uncompiled)."""
    graph = StateGraph(AppState)

    # Add nodes
    graph.add_node("orchestrator", orchestrator_agent)
    graph.add_node("researcher", researcher_agent)
    graph.add_node("analyst", analyst_agent)
    graph.add_node("writer", writer_agent)
    graph.add_node("fact_checker", fact_checker_agent)
    graph.add_node("human_approval", human_approval_node)

    # Entry point
    graph.add_edge(START, "orchestrator")

    # Orchestrator → parallel researchers via Send()
    graph.add_conditional_edges("orchestrator", route_after_orchestrator)

    # Researchers → analyst (all parallel results merge via reducer)
    graph.add_edge("researcher", "analyst")

    # Linear flow: analyst → writer → fact_checker → human_approval
    graph.add_edge("analyst", "writer")
    graph.add_edge("writer", "fact_checker")
    graph.add_edge("fact_checker", "human_approval")

    # Human approval → conditional routing
    graph.add_conditional_edges("human_approval", route_after_approval)

    return graph


async def get_compiled_graph():
    """Return the compiled graph with SQLite checkpointer.

    The AsyncSqliteSaver persists all graph state to disk so sessions
    survive server restarts.
    """
    graph = build_graph()
    checkpointer = AsyncSqliteSaver.from_conn_string(settings.DB_PATH)
    await checkpointer.setup()
    compiled = graph.compile(
        checkpointer=checkpointer,
        interrupt_before=["human_approval"],
    )
    return compiled, checkpointer
