"""Tavily web search wrapper with error handling."""

from __future__ import annotations

import os
from config import settings

# Set the API key before importing Tavily to ensure it picks it up
os.environ["TAVILY_API_KEY"] = settings.TAVILY_API_KEY

from langchain_tavily import TavilySearch


def get_search_tool() -> TavilySearch:
    """Return a configured Tavily search instance."""
    return TavilySearch(
        max_results=5,
        search_depth="advanced",
    )


async def search_web(query: str) -> list[dict]:
    """Execute a web search and return structured results.

    Returns a list of dicts with keys: title, url, content, score.
    Handles errors gracefully so one failed search doesn't crash the pipeline.
    """
    try:
        tool = get_search_tool()
        raw = await tool.ainvoke({"query": query})

        # Normalize the response — Tavily can return different shapes
        if isinstance(raw, str):
            return [{"title": "Search Result", "url": "", "content": raw, "score": 0.5}]
        if isinstance(raw, list):
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "content": r.get("content", ""),
                    "score": r.get("score", 0.0),
                }
                for r in raw
            ]
        if isinstance(raw, dict) and "results" in raw:
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "content": r.get("content", ""),
                    "score": r.get("score", 0.0),
                }
                for r in raw["results"]
            ]
        return [{"title": "Search Result", "url": "", "content": str(raw), "score": 0.5}]
    except Exception as e:
        return [{"title": "Search Error", "url": "", "content": f"Search failed: {e}", "score": 0.0}]
