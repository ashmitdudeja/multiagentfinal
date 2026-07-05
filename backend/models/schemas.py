"""Pydantic schemas for API request / response serialisation."""

from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


# ── Requests ──────────────────────────────────────────────────────────────────

class ResearchRequest(BaseModel):
    """Start a new research session."""
    topic: str = Field(..., min_length=3, max_length=500, description="Research topic")


class ApprovalRequest(BaseModel):
    """Human-in-the-loop approval or rejection."""
    approved: bool
    feedback: str = Field(default="", max_length=2000)


# ── Response sub-models ───────────────────────────────────────────────────────

class ClaimVerdictResponse(BaseModel):
    """Single fact-check verdict for the frontend."""
    claim: str
    verdict: str  # verified | unverified | disputed | modified
    confidence: float
    source_url: str
    source_title: str
    reasoning: str
    suggested_fix: str


class AgentLogResponse(BaseModel):
    """Single agent activity entry."""
    agent: str
    status: str
    message: str
    timestamp: str


# ── Responses ─────────────────────────────────────────────────────────────────

class ResearchStartResponse(BaseModel):
    """Returned when a new research session is created."""
    session_id: str
    status: str
    topic: str


class ResearchStatusResponse(BaseModel):
    """Returned on status polling."""
    session_id: str
    status: str
    current_agent: str = ""
    topic: str = ""
    subtasks: list[str] = []
    agent_logs: list[AgentLogResponse] = []
    draft_report: str = ""
    fact_check_results: list[ClaimVerdictResponse] = []
    final_report: str = ""
    errors: list[str] = []


class SessionListItem(BaseModel):
    """Summary of a past research session."""
    session_id: str
    topic: str
    status: str
    created_at: str


class SessionListResponse(BaseModel):
    """List of all past sessions."""
    sessions: list[SessionListItem] = []


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"
    missing_keys: list[str] = []
