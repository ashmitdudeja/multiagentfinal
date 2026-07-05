"""Writer Agent — compiles structured insights into a professional Markdown report.

Receives insights from the Analyst and human feedback (if this is a revision
after rejection), then produces a comprehensive research report.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json

from langchain_core.messages import HumanMessage, SystemMessage

from services.llm import get_llm
from services.memory import shared_memory
from models.state import AppState


WRITER_SYSTEM_PROMPT = """You are a professional research report writer. You receive structured insights and must compile them into a comprehensive, well-organized Markdown report.

REPORT STRUCTURE (use these exact headings):
# {topic} — Research Report

## Executive Summary
A 3-4 sentence overview of the key findings.

## Key Findings
Bulleted list of the 5-8 most important discoveries.

## Detailed Analysis

### [Section for each major theme/subtask]
In-depth discussion with data, quotes, and analysis.

## Challenges & Considerations
Known limitations, risks, or debates in this area.

## Future Outlook
Predictions and emerging trends.

## Sources
Numbered list of all sources cited in the report, with URLs.

RULES:
1. Write in a professional, analytical tone — suitable for consultants and executives.
2. Include specific statistics, numbers, and data points wherever available.
3. Attribute claims to their sources using inline citations like [Source Name].
4. The report should be 800-1500 words.
5. Use proper Markdown formatting: headers, bold, lists, blockquotes for quotes.
6. Do NOT fabricate data — only use what the insights provide.
"""

REVISION_PROMPT = """The previous draft was REJECTED by the human reviewer with this feedback:

{feedback}

Please revise the report to address this feedback while keeping the same structure.
Original draft for reference:
{draft}
"""


async def writer_agent(state: AppState) -> dict:
    """Compile insights into a professional research report."""
    insights = state.get("insights", [])
    topic = state.get("topic", "")
    human_feedback = state.get("human_feedback", "")
    previous_draft = state.get("draft_report", "")
    session_id = state.get("memory_context", {}).get("session_id", "unknown")
    now = datetime.now(timezone.utc).isoformat()

    llm = get_llm(temperature=0.5)  # Slightly more creative for writing

    # Build insight text for the LLM
    insight_text_parts = []
    for i, insight in enumerate(insights, 1):
        category = insight.get("category", "general")
        text = insight.get("insight", "")
        source = insight.get("source_title", "") or insight.get("source_url", "")
        insight_text_parts.append(f"{i}. [{category.upper()}] {text} — Source: {source}")

    insights_formatted = "\n".join(insight_text_parts)

    # Check if this is a revision (human rejected and gave feedback)
    if human_feedback and previous_draft:
        user_content = REVISION_PROMPT.format(
            feedback=human_feedback,
            draft=previous_draft,
        ) + f"\n\nInsights to incorporate:\n{insights_formatted}"
        log_message = "Revised report based on human feedback"
    else:
        user_content = f"Topic: {topic}\n\nStructured insights:\n{insights_formatted}"
        log_message = f"Compiled report from {len(insights)} insights"

    # Get context from shared memory
    memory_context = shared_memory.get_context_summary(session_id)

    messages = [
        SystemMessage(content=WRITER_SYSTEM_PROMPT),
        HumanMessage(content=f"Additional context from previous agents:\n{memory_context}\n\n{user_content}"),
    ]

    response = await llm.ainvoke(messages)
    draft = response.content.strip()

    # Store in shared memory
    shared_memory.store(session_id, "draft_word_count", str(len(draft.split())), agent="writer")

    return {
        "draft_report": draft,
        "current_agent": "fact_checker",
        "status": "fact_checking",
        "agent_logs": [{
            "agent": "writer",
            "status": "completed",
            "message": f"{log_message} ({len(draft.split())} words)",
            "timestamp": now,
        }],
    }
