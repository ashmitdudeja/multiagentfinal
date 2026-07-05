"""Lightweight shared memory store for cross-agent context.

This is a simple in-memory implementation that mimics Mem0's API surface.
It can be swapped with the real Mem0 client later by implementing the
same store / retrieve / get_context_summary interface.
"""

from __future__ import annotations

import threading
from datetime import datetime, timezone


class SharedMemory:
    """Thread-safe in-memory key-value store with tagging."""

    def __init__(self):
        self._store: dict[str, list[dict]] = {}
        self._lock = threading.Lock()

    def store(self, session_id: str, key: str, value: str, agent: str = "") -> None:
        """Store a memory item tagged by agent and key."""
        with self._lock:
            if session_id not in self._store:
                self._store[session_id] = []
            self._store[session_id].append({
                "key": key,
                "value": value,
                "agent": agent,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

    def retrieve(self, session_id: str, key: str | None = None) -> list[dict]:
        """Retrieve memories for a session, optionally filtered by key."""
        with self._lock:
            items = self._store.get(session_id, [])
            if key:
                return [i for i in items if i["key"] == key]
            return list(items)

    def get_context_summary(self, session_id: str) -> str:
        """Return a human-readable summary of all stored context for a session."""
        items = self.retrieve(session_id)
        if not items:
            return "No prior context available."
        lines = []
        for item in items:
            agent_tag = f"[{item['agent']}] " if item["agent"] else ""
            lines.append(f"- {agent_tag}{item['key']}: {item['value']}")
        return "\n".join(lines)

    def clear(self, session_id: str) -> None:
        """Clear all memories for a session."""
        with self._lock:
            self._store.pop(session_id, None)


# Singleton instance shared across all agents
shared_memory = SharedMemory()
