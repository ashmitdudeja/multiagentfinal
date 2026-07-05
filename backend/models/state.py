"""LangGraph shared state definition for the multi-agent research workflow."""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict


class ClaimVerdict(TypedDict):
    """Structured output from the fact-checker agent for a single claim."""

    claim: str  # The exact claim extracted from the draft report
    verdict: str  # "verified" | "unverified" | "disputed" | "modified"
    confidence: float  # 0.0 – 1.0 confidence score
    source_url: str  # URL of the source used to verify (or "" if none)
    source_title: str  # Human-readable source name
    reasoning: str  # Brief explanation of why this verdict was given
    suggested_fix: str  # If verdict != "verified", suggested correction (or "")


class SubtaskResearch(TypedDict):
    """Research results for a single subtask."""

    subtask: str
    query: str
    results: list[dict]
    sources: list[str]


class AgentLog(TypedDict):
    """Log entry for a single agent action."""

    agent: str
    status: str  # "started" | "completed" | "error"
    message: str
    timestamp: str


class AppState(TypedDict):
    """Full shared state for the LangGraph research workflow.

    Fields using Annotated[list, operator.add] are *reducer fields* — 
    each node's return value is appended (not replaced), which is 
    critical for the parallel Send() fan-out in the researcher stage.
    """

    topic: str  # Original research topic from the user
    subtasks: list[str]  # Generated subtasks (4-6)
    raw_research: Annotated[list[dict], operator.add]  # Merged parallel results
    insights: Annotated[list[dict], operator.add]  # Structured insights
    draft_report: str  # Writer's markdown draft
    fact_check_results: list[ClaimVerdict]  # Structured verdicts
    final_report: str  # Approved final report
    current_agent: str  # Currently active agent name
    status: str  # Workflow status
    human_feedback: str  # Reviewer feedback (if rejected)
    agent_logs: Annotated[list[dict], operator.add]  # Timeline of agent actions
    errors: Annotated[list[str], operator.add]  # Error log
    memory_context: dict  # Shared cross-agent memory
