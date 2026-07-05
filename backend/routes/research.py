"""Research API routes — start, poll, approve, recover, and list sessions."""

from __future__ import annotations

import uuid
import asyncio
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from models.schemas import (
    ResearchRequest,
    ApprovalRequest,
    ResearchStartResponse,
    ResearchStatusResponse,
    SessionListItem,
    SessionListResponse,
    AgentLogResponse,
    ClaimVerdictResponse,
)
from graph.workflow import get_compiled_graph

router = APIRouter(prefix="/api/research", tags=["research"])

# ── Module-level state ────────────────────────────────────────────────────────
# We cache the compiled graph + checkpointer for the lifetime of the process.
_graph = None
_checkpointer = None

# In-memory registry of sessions (topic + created_at) since SqliteSaver
# stores serialised graph state, not our metadata directly.
_session_registry: dict[str, dict] = {}


async def _get_graph():
    """Lazy-initialise the compiled graph."""
    global _graph, _checkpointer
    if _graph is None:
        _graph, _checkpointer = await get_compiled_graph()
    return _graph


def _thread_config(session_id: str) -> dict:
    """Build the LangGraph config dict for a given session."""
    return {"configurable": {"thread_id": session_id}}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _extract_status(state: dict | None) -> ResearchStatusResponse:
    """Convert raw graph state to a response model."""
    if not state:
        return ResearchStatusResponse(session_id="", status="unknown")

    values = state if isinstance(state, dict) and "topic" in state else state.get("values", state)

    return ResearchStatusResponse(
        session_id=values.get("memory_context", {}).get("session_id", ""),
        status=values.get("status", "unknown"),
        current_agent=values.get("current_agent", ""),
        topic=values.get("topic", ""),
        subtasks=values.get("subtasks", []),
        agent_logs=[
            AgentLogResponse(**log) for log in values.get("agent_logs", [])
        ],
        draft_report=values.get("draft_report", ""),
        fact_check_results=[
            ClaimVerdictResponse(**v) for v in values.get("fact_check_results", [])
        ],
        final_report=values.get("final_report", ""),
        errors=values.get("errors", []),
    )


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("", response_model=ResearchStartResponse)
async def start_research(req: ResearchRequest):
    """Start a new research session.

    Creates a unique session ID, kicks off the LangGraph workflow in the
    background, and returns immediately so the frontend can start polling.
    """
    graph = await _get_graph()
    session_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    # Register session
    _session_registry[session_id] = {
        "topic": req.topic,
        "status": "starting",
        "created_at": now,
    }

    initial_state = {
        "topic": req.topic,
        "subtasks": [],
        "raw_research": [],
        "insights": [],
        "draft_report": "",
        "fact_check_results": [],
        "final_report": "",
        "current_agent": "orchestrator",
        "status": "starting",
        "human_feedback": "",
        "agent_logs": [{
            "agent": "system",
            "status": "started",
            "message": f"Research session started for: {req.topic}",
            "timestamp": now,
        }],
        "errors": [],
        "memory_context": {"session_id": session_id},
    }

    config = _thread_config(session_id)

    # Run the graph in the background so the API returns immediately
    async def _run():
        try:
            async for _event in graph.astream(initial_state, config=config):
                pass  # Events stream through — state is persisted by checkpointer
        except Exception as e:
            print(f"[ERROR] Session {session_id}: {e}")
            _session_registry[session_id]["status"] = "error"

    asyncio.create_task(_run())

    return ResearchStartResponse(
        session_id=session_id,
        status="starting",
        topic=req.topic,
    )


@router.get("/{session_id}/status", response_model=ResearchStatusResponse)
async def get_status(session_id: str):
    """Poll the current status of a research session."""
    graph = await _get_graph()
    config = _thread_config(session_id)

    try:
        state = await graph.aget_state(config)
        if state and state.values:
            return _extract_status(state.values)
    except Exception:
        pass

    # Fallback to registry
    if session_id in _session_registry:
        return ResearchStatusResponse(
            session_id=session_id,
            status=_session_registry[session_id].get("status", "unknown"),
            topic=_session_registry[session_id].get("topic", ""),
        )

    raise HTTPException(status_code=404, detail="Session not found")


@router.post("/{session_id}/approve", response_model=ResearchStatusResponse)
async def approve_report(session_id: str, req: ApprovalRequest):
    """Approve or reject the draft report (human-in-the-loop gate)."""
    graph = await _get_graph()
    config = _thread_config(session_id)

    try:
        state = await graph.aget_state(config)
        if not state or not state.values:
            raise HTTPException(status_code=404, detail="Session not found")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=404, detail="Session not found")

    current_status = state.values.get("status", "")
    if current_status != "awaiting_approval":
        raise HTTPException(
            status_code=400,
            detail=f"Session is not awaiting approval (status: {current_status})"
        )

    now = datetime.now(timezone.utc).isoformat()

    if req.approved:
        # Approve: set final report and mark complete
        update = {
            "status": "approved",
            "final_report": state.values.get("draft_report", ""),
            "human_feedback": "",
            "agent_logs": [{
                "agent": "human_approval",
                "status": "completed",
                "message": "Report approved by human reviewer",
                "timestamp": now,
            }],
        }
    else:
        # Reject: store feedback and route back to writer
        update = {
            "status": "revising",
            "human_feedback": req.feedback or "Please improve the report.",
            "agent_logs": [{
                "agent": "human_approval",
                "status": "completed",
                "message": f"Report rejected — feedback: {req.feedback[:100]}",
                "timestamp": now,
            }],
        }

    # Update the state and resume the graph
    await graph.aupdate_state(config, update)

    # Resume the graph from the interrupt
    async def _resume():
        try:
            async for _event in graph.astream(None, config=config):
                pass
        except Exception as e:
            print(f"[ERROR] Resume session {session_id}: {e}")

    asyncio.create_task(_resume())

    # Return updated status
    updated_state = await graph.aget_state(config)
    return _extract_status(updated_state.values)


@router.get("/{session_id}/report")
async def get_report(session_id: str):
    """Get the final approved report."""
    graph = await _get_graph()
    config = _thread_config(session_id)

    try:
        state = await graph.aget_state(config)
        if state and state.values:
            final = state.values.get("final_report", "")
            draft = state.values.get("draft_report", "")
            return {
                "session_id": session_id,
                "report": final or draft,
                "status": state.values.get("status", "unknown"),
            }
    except Exception:
        pass

    raise HTTPException(status_code=404, detail="Session not found")


@router.get("/{session_id}/recover", response_model=ResearchStatusResponse)
async def recover_session(session_id: str):
    """Recovery endpoint — returns full state so frontend can resume.

    Called on page load when localStorage has an active session_id.
    Returns the same shape as /status but is semantically a "reconnect".
    """
    return await get_status(session_id)


@router.get("/sessions/list", response_model=SessionListResponse)
async def list_sessions():
    """List all past research sessions."""
    sessions = []
    for sid, meta in _session_registry.items():
        sessions.append(
            SessionListItem(
                session_id=sid,
                topic=meta.get("topic", ""),
                status=meta.get("status", "unknown"),
                created_at=meta.get("created_at", ""),
            )
        )
    # Most recent first
    sessions.sort(key=lambda s: s.created_at, reverse=True)
    return SessionListResponse(sessions=sessions)
