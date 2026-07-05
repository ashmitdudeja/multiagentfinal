import { useState, useCallback, useEffect } from "react";
import { api } from "../lib/api";
import { usePolling } from "./usePolling";

const SESSION_KEY = "research_session_id";

/**
 * Core hook managing the full research lifecycle:
 * - Start research → stores session_id in localStorage
 * - Poll for status updates
 * - Approve / reject the report
 * - Recover session on mount (handles tab close mid-research)
 * - Clear session on completion
 */
export function useResearch() {
  const [sessionId, setSessionId] = useState(null);
  const [status, setStatus] = useState("idle"); // idle | starting | researching | analyzing | writing | fact_checking | awaiting_approval | revising | approved | error
  const [topic, setTopic] = useState("");
  const [subtasks, setSubtasks] = useState([]);
  const [agentLogs, setAgentLogs] = useState([]);
  const [draftReport, setDraftReport] = useState("");
  const [factCheckResults, setFactCheckResults] = useState([]);
  const [finalReport, setFinalReport] = useState("");
  const [errors, setErrors] = useState([]);
  const [currentAgent, setCurrentAgent] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  // ── Apply state from a status response ──
  const applyStatus = useCallback((data) => {
    if (data.status) setStatus(data.status);
    if (data.current_agent) setCurrentAgent(data.current_agent);
    if (data.topic) setTopic(data.topic);
    if (data.subtasks?.length) setSubtasks(data.subtasks);
    if (data.agent_logs?.length) setAgentLogs(data.agent_logs);
    if (data.draft_report) setDraftReport(data.draft_report);
    if (data.fact_check_results?.length) setFactCheckResults(data.fact_check_results);
    if (data.final_report) setFinalReport(data.final_report);
    if (data.errors?.length) setErrors(data.errors);
  }, []);

  // ── Polling callback ──
  const pollFn = useCallback(async () => {
    if (!sessionId) return null;
    try {
      const data = await api.getStatus(sessionId);
      applyStatus(data);

      // Stop polling when we reach a terminal or paused state
      if (["awaiting_approval", "approved", "error"].includes(data.status)) {
        return "stop";
      }
      return data;
    } catch {
      return null;
    }
  }, [sessionId, applyStatus]);

  // ── Polling (2s interval, pauses on visibilitychange) ──
  const isActive = !!sessionId && !["idle", "awaiting_approval", "approved", "error"].includes(status);
  usePolling(pollFn, 2000, isActive);

  // ── Session recovery on mount ──
  useEffect(() => {
    const saved = localStorage.getItem(SESSION_KEY);
    if (saved) {
      api.recoverSession(saved)
        .then((data) => {
          setSessionId(saved);
          applyStatus(data);
        })
        .catch(() => {
          localStorage.removeItem(SESSION_KEY);
        });
    }
  }, [applyStatus]);

  // ── Start research ──
  const startResearch = useCallback(async (newTopic) => {
    setIsLoading(true);
    setStatus("starting");
    setTopic(newTopic);
    setSubtasks([]);
    setAgentLogs([]);
    setDraftReport("");
    setFactCheckResults([]);
    setFinalReport("");
    setErrors([]);

    try {
      const data = await api.startResearch(newTopic);
      setSessionId(data.session_id);
      localStorage.setItem(SESSION_KEY, data.session_id);
      setStatus(data.status);
    } catch (err) {
      setStatus("error");
      setErrors([err.message]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // ── Approve report ──
  const approveReport = useCallback(async (feedback = "") => {
    if (!sessionId) return;
    setIsLoading(true);
    try {
      const data = await api.approve(sessionId, true, feedback);
      applyStatus(data);
      localStorage.removeItem(SESSION_KEY);
    } catch (err) {
      setErrors((prev) => [...prev, err.message]);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, applyStatus]);

  // ── Reject report ──
  const rejectReport = useCallback(async (feedback) => {
    if (!sessionId) return;
    setIsLoading(true);
    try {
      const data = await api.approve(sessionId, false, feedback);
      applyStatus(data);
      // Don't clear localStorage — still in progress
    } catch (err) {
      setErrors((prev) => [...prev, err.message]);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, applyStatus]);

  // ── Reset to start new research ──
  const resetSession = useCallback(() => {
    setSessionId(null);
    setStatus("idle");
    setCurrentAgent("");
    setTopic("");
    setSubtasks([]);
    setAgentLogs([]);
    setDraftReport("");
    setFactCheckResults([]);
    setFinalReport("");
    setErrors([]);
    localStorage.removeItem(SESSION_KEY);
  }, []);

  return {
    sessionId,
    status,
    currentAgent,
    topic,
    subtasks,
    agentLogs,
    draftReport,
    factCheckResults,
    finalReport,
    errors,
    isLoading,
    startResearch,
    approveReport,
    rejectReport,
    resetSession,
  };
}
