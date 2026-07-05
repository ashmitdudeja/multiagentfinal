const API_BASE = "http://localhost:8000";

/**
 * Lightweight fetch wrapper with error handling.
 */
async function request(method, path, body = null) {
  const opts = {
    method,
    headers: { "Content-Type": "application/json" },
  };
  if (body) opts.body = JSON.stringify(body);

  const res = await fetch(`${API_BASE}${path}`, opts);

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Request failed: ${res.status}`);
  }

  return res.json();
}

// ── Public API ───────────────────────────────────────────────────────────────

export const api = {
  /** Health check */
  health: () => request("GET", "/health"),

  /** Start a new research session */
  startResearch: (topic) => request("POST", "/api/research", { topic }),

  /** Poll session status */
  getStatus: (sessionId) => request("GET", `/api/research/${sessionId}/status`),

  /** Approve or reject the report */
  approve: (sessionId, approved, feedback = "") =>
    request("POST", `/api/research/${sessionId}/approve`, { approved, feedback }),

  /** Get the final report */
  getReport: (sessionId) => request("GET", `/api/research/${sessionId}/report`),

  /** Recover a session (reconnect after tab close) */
  recoverSession: (sessionId) =>
    request("GET", `/api/research/${sessionId}/recover`),

  /** List all past sessions */
  listSessions: () => request("GET", "/api/research/sessions/list"),
};
