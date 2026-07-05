"""Analyst Agent — extracts and structures key insights from raw research data.

Receives the merged raw_research from all parallel researcher instances,
calls Gemini to extract key insights, statistics, quotes, and trends,
and structures them into categorized insight objects.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from langchain_core.messages import HumanMessage, SystemMessage

from services.llm import get_llm
from services.memory import shared_memory
from models.state import AppState


ANALYST_SYSTEM_PROMPT = """You are a research analyst. You receive raw search results from multiple subtasks and must extract and structure the most important insights.

For each piece of raw research data, extract:
1. Key facts and statistics (with source attribution)
2. Expert quotes or notable opinions
3. Trends and patterns across sources
4. Contrasting viewpoints or debates
5. Data points that could be fact-checked

OUTPUT FORMAT — Return a JSON array of insight objects:
[
  {
    "category": "statistic" | "trend" | "quote" | "fact" | "debate" | "prediction",
    "insight": "The actual insight text",
    "source_url": "URL where this was found",
    "source_title": "Name of the source",
    "confidence": 0.0-1.0,
    "subtask": "Which subtask this relates to"
  }
]

RULES:
- Extract 3-5 insights per subtask
- Prioritise data-backed claims over opinions
- Include the source URL for every insight
- Flag any contradictions between sources
- Return ONLY valid JSON, no markdown fences, no explanation
"""


async def analyst_agent(state: AppState) -> dict:
    """Extract structured insights from raw research data."""
    raw_research = state.get("raw_research", [])
    topic = state.get("topic", "")
    session_id = state.get("memory_context", {}).get("session_id", "unknown")
    now = datetime.now(timezone.utc).isoformat()

    if not raw_research:
        return {
            "insights": [],
            "current_agent": "writer",
            "status": "writing",
            "agent_logs": [{
                "agent": "analyst",
                "status": "completed",
                "message": "No raw research data to analyse — passing through",
                "timestamp": now,
            }],
        }

    # Build a condensed summary of all research for the LLM
    research_summary_parts = []
    for entry in raw_research:
        subtask = entry.get("subtask", "Unknown subtask")
        results = entry.get("results", [])
        part = f"\n### Subtask: {subtask}\n"
        for r in results[:5]:  # Limit to 5 results per subtask
            part += f"\n**{r.get('title', 'Untitled')}** ({r.get('url', '')})\n"
            content = r.get("content", "")[:800]  # Truncate long content
            part += f"{content}\n"
        research_summary_parts.append(part)

    research_text = "\n---\n".join(research_summary_parts)

    llm = get_llm(temperature=0.1)
    messages = [
        SystemMessage(content=ANALYST_SYSTEM_PROMPT),
        HumanMessage(
            content=f"Research topic: {topic}\n\nRaw research data:\n{research_text}"
        ),
    ]

    response = await llm.ainvoke(messages)
    content = response.content.strip()

    # Parse JSON — strip markdown fences
    if content.startswith("```"):
        content = content.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

    try:
        insights = json.loads(content)
        if not isinstance(insights, list):
            raise ValueError("Expected a list")
    except (json.JSONDecodeError, ValueError):
        # Fallback: wrap the response as a single insight
        insights = [{
            "category": "summary",
            "insight": content[:1000],
            "source_url": "",
            "source_title": "",
            "confidence": 0.5,
            "subtask": "general",
        }]

    # Store in shared memory
    shared_memory.store(
        session_id,
        "insights_count",
        str(len(insights)),
        agent="analyst",
    )

    return {
        "insights": insights,
        "current_agent": "writer",
        "status": "writing",
        "agent_logs": [{
            "agent": "analyst",
            "status": "completed",
            "message": f"Extracted {len(insights)} structured insights from {len(raw_research)} research subtasks",
            "timestamp": now,
        }],
    }
