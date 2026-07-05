"""Orchestrator Agent — breaks a research topic into parallel subtasks.

This agent is the entry point of the LangGraph workflow. It receives
the raw user topic, calls Gemini to decompose it into 4-6 focused
subtasks, and uses LangGraph's Send() to fan them out in parallel
to individual Researcher nodes.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from langchain_core.messages import HumanMessage, SystemMessage

from services.llm import get_llm
from services.memory import shared_memory
from models.state import AppState


ORCHESTRATOR_SYSTEM_PROMPT = """You are a research orchestrator. Your job is to break down a research topic into 4-6 focused, non-overlapping subtasks that together will provide comprehensive coverage.

RULES:
1. Generate exactly 4 to 6 subtasks — no more, no fewer.
2. Each subtask must be specific enough for a web search query.
3. Subtasks should cover different angles: definition/overview, current trends, key players, challenges, future outlook, real-world applications, statistics/data, etc.
4. Do NOT overlap — each subtask should cover a unique dimension.
5. Return ONLY a valid JSON array of strings. No markdown, no explanation.

EXAMPLE:
Topic: "Impact of AI on healthcare"
Output:
["Current AI applications in medical diagnosis and imaging", "AI-powered drug discovery and development timelines", "Healthcare AI market size and growth statistics 2024", "Regulatory challenges and ethical concerns for AI in healthcare", "Case studies of hospitals using AI successfully"]
"""


async def orchestrator_agent(state: AppState) -> dict:
    """Decompose the research topic into 4-6 subtasks."""
    topic = state["topic"]
    session_id = state.get("memory_context", {}).get("session_id", "unknown")
    now = datetime.now(timezone.utc).isoformat()

    llm = get_llm(temperature=0.1)

    messages = [
        SystemMessage(content=ORCHESTRATOR_SYSTEM_PROMPT),
        HumanMessage(content=f"Break this topic into research subtasks:\n\n{topic}"),
    ]

    response = await llm.ainvoke(messages)
    content = response.content.strip()

    # Parse the JSON array — strip markdown fences if the model wraps them
    if content.startswith("```"):
        content = content.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

    try:
        subtasks = json.loads(content)
        if not isinstance(subtasks, list) or len(subtasks) < 2:
            raise ValueError("Invalid subtask list")
    except (json.JSONDecodeError, ValueError):
        # Fallback: split by newlines
        subtasks = [line.strip("- •").strip() for line in content.split("\n") if line.strip()]
        subtasks = subtasks[:6] or [f"General research on: {topic}"]

    # Store in shared memory
    shared_memory.store(session_id, "subtasks", json.dumps(subtasks), agent="orchestrator")

    return {
        "subtasks": subtasks,
        "current_agent": "researcher",
        "status": "researching",
        "agent_logs": [
            {
                "agent": "orchestrator",
                "status": "completed",
                "message": f"Decomposed topic into {len(subtasks)} subtasks",
                "timestamp": now,
            }
        ],
    }
