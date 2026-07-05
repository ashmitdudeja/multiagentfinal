"""Researcher Agent — executes web search for a single subtask.

Each instance of this agent handles ONE subtask. The orchestrator uses
LangGraph's Send() to spawn multiple parallel researcher instances.
Results are merged automatically via the operator.add reducer on
the `raw_research` field in AppState.
"""

from __future__ import annotations

from datetime import datetime, timezone

from services.llm import get_llm
from services.search import search_web
from services.memory import shared_memory
from models.state import AppState

from langchain_core.messages import HumanMessage, SystemMessage


QUERY_REFINE_PROMPT = """You are a search query optimizer. Given a research subtask, generate 1-2 focused web search queries that will find the most relevant, recent, and authoritative information.

RULES:
1. Return ONLY the search queries, one per line.
2. Make queries specific and search-engine friendly.
3. Include year markers (e.g. "2024" or "2025") for recency when appropriate.
4. Do NOT add explanations.

Subtask: {subtask}
"""


async def researcher_agent(state: AppState) -> dict:
    """Research a single subtask using Tavily web search.

    This node is invoked via Send() — one instance per subtask.
    The `subtask` field is injected by the orchestrator's Send() call.
    """
    # The subtask comes from the Send() payload merged into state
    subtask = state.get("subtask", "")
    topic = state.get("topic", "")
    session_id = state.get("memory_context", {}).get("session_id", "unknown")
    now = datetime.now(timezone.utc).isoformat()

    if not subtask:
        return {
            "raw_research": [],
            "agent_logs": [{
                "agent": "researcher",
                "status": "error",
                "message": "No subtask provided",
                "timestamp": now,
            }],
            "errors": ["Researcher received empty subtask"],
        }

    # Step 1: Refine the subtask into optimized search queries
    llm = get_llm(temperature=0.2)
    refine_msg = [
        SystemMessage(content=QUERY_REFINE_PROMPT.format(subtask=subtask)),
        HumanMessage(content=f"Research topic context: {topic}"),
    ]
    query_response = await llm.ainvoke(refine_msg)
    queries = [q.strip() for q in query_response.content.strip().split("\n") if q.strip()]
    if not queries:
        queries = [subtask]

    # Step 2: Execute searches for each query
    all_results = []
    all_sources = []

    for query in queries[:2]:  # Cap at 2 queries per subtask to save API calls
        results = await search_web(query)
        for r in results:
            # Deduplicate by URL
            if r.get("url") and r["url"] not in all_sources:
                all_sources.append(r["url"])
                all_results.append(r)

    # Store in shared memory for cross-agent context
    shared_memory.store(
        session_id,
        f"research_{subtask[:50]}",
        f"Found {len(all_results)} results from {len(all_sources)} sources",
        agent="researcher",
    )

    research_entry = {
        "subtask": subtask,
        "queries": queries[:2],
        "results": all_results,
        "sources": all_sources,
        "result_count": len(all_results),
    }

    return {
        "raw_research": [research_entry],
        "agent_logs": [{
            "agent": "researcher",
            "status": "completed",
            "message": f"Subtask '{subtask[:60]}…' — found {len(all_results)} results from {len(all_sources)} sources",
            "timestamp": now,
        }],
    }
