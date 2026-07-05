"""Fact-Checker Agent — validates claims in the draft report with structured verdicts.

Produces a list of ClaimVerdict objects, each containing:
- claim: the exact claim text
- verdict: verified | unverified | disputed | modified
- confidence: 0.0-1.0
- source_url: supporting source
- source_title: human-readable source name
- reasoning: explanation
- suggested_fix: correction if not verified
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from langchain_core.messages import HumanMessage, SystemMessage

from services.llm import get_llm
from services.memory import shared_memory
from models.state import AppState


FACT_CHECKER_SYSTEM_PROMPT = """You are a rigorous fact-checker. You receive a draft research report and the raw source data that was used to write it. Your job is to verify every significant factual claim in the report.

For EACH factual claim (statistics, dates, names, market sizes, percentages, rankings, quotes):

1. Check if the claim is supported by the provided source data.
2. Assign a verdict:
   - "verified": Source data directly supports this claim
   - "unverified": No source in the provided data supports this claim
   - "disputed": Sources contradict each other about this claim
   - "modified": Partially correct but needs rewording for accuracy
3. Assign a confidence score (0.0 to 1.0).
4. Cite the specific source URL that supports or contradicts the claim.
5. Provide brief reasoning.
6. If the verdict is not "verified", suggest a fix.

OUTPUT FORMAT — Return a JSON array of verdict objects:
[
  {
    "claim": "The exact claim from the report",
    "verdict": "verified",
    "confidence": 0.92,
    "source_url": "https://...",
    "source_title": "Source Name",
    "reasoning": "Why this verdict was given",
    "suggested_fix": ""
  }
]

RULES:
- Check ALL significant factual claims (aim for 5-15 claims per report)
- Be strict — only mark "verified" if a source clearly supports the claim
- Opinions and subjective statements should be skipped (don't fact-check those)
- Return ONLY valid JSON, no markdown fences, no explanation text
"""


async def fact_checker_agent(state: AppState) -> dict:
    """Fact-check the draft report against source data."""
    draft = state.get("draft_report", "")
    raw_research = state.get("raw_research", [])
    topic = state.get("topic", "")
    session_id = state.get("memory_context", {}).get("session_id", "unknown")
    now = datetime.now(timezone.utc).isoformat()

    if not draft:
        return {
            "fact_check_results": [],
            "current_agent": "human_approval",
            "status": "awaiting_approval",
            "agent_logs": [{
                "agent": "fact_checker",
                "status": "completed",
                "message": "No draft to fact-check",
                "timestamp": now,
            }],
        }

    # Build source reference text
    source_parts = []
    for entry in raw_research:
        subtask = entry.get("subtask", "")
        for r in entry.get("results", []):
            title = r.get("title", "Untitled")
            url = r.get("url", "")
            content = r.get("content", "")[:500]
            source_parts.append(f"**{title}** ({url})\n{content}")

    sources_text = "\n---\n".join(source_parts[:30])  # Limit to 30 sources

    llm = get_llm(temperature=0.1)  # Very deterministic for fact-checking
    messages = [
        SystemMessage(content=FACT_CHECKER_SYSTEM_PROMPT),
        HumanMessage(
            content=f"TOPIC: {topic}\n\n"
            f"DRAFT REPORT TO FACT-CHECK:\n{draft}\n\n"
            f"SOURCE DATA TO VERIFY AGAINST:\n{sources_text}"
        ),
    ]

    response = await llm.ainvoke(messages)
    content = response.content.strip()

    # Parse JSON
    if content.startswith("```"):
        content = content.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

    try:
        verdicts = json.loads(content)
        if not isinstance(verdicts, list):
            raise ValueError("Expected a list")
    except (json.JSONDecodeError, ValueError):
        # Fallback: create a single unverified verdict
        verdicts = [{
            "claim": "Could not parse fact-check results",
            "verdict": "unverified",
            "confidence": 0.0,
            "source_url": "",
            "source_title": "",
            "reasoning": f"Fact-checker returned unparseable response: {content[:200]}",
            "suggested_fix": "Manual review required",
        }]

    # Ensure all verdicts have the required fields
    clean_verdicts = []
    for v in verdicts:
        clean_verdicts.append({
            "claim": v.get("claim", ""),
            "verdict": v.get("verdict", "unverified"),
            "confidence": float(v.get("confidence", 0.5)),
            "source_url": v.get("source_url", ""),
            "source_title": v.get("source_title", ""),
            "reasoning": v.get("reasoning", ""),
            "suggested_fix": v.get("suggested_fix", ""),
        })

    # Stats for logging
    verified = sum(1 for v in clean_verdicts if v["verdict"] == "verified")
    total = len(clean_verdicts)
    avg_confidence = (
        sum(v["confidence"] for v in clean_verdicts) / total if total else 0
    )

    shared_memory.store(
        session_id,
        "fact_check_summary",
        f"{verified}/{total} verified, avg confidence {avg_confidence:.0%}",
        agent="fact_checker",
    )

    return {
        "fact_check_results": clean_verdicts,
        "current_agent": "human_approval",
        "status": "awaiting_approval",
        "agent_logs": [{
            "agent": "fact_checker",
            "status": "completed",
            "message": f"Checked {total} claims — {verified} verified, {total - verified} flagged (avg confidence: {avg_confidence:.0%})",
            "timestamp": now,
        }],
    }
