import { useState, useEffect } from "react";
import { useResearch } from "./hooks/useResearch";
import { api } from "./lib/api";

import Layout from "./components/Layout";
import TopicInput from "./components/TopicInput";
import AgentTimeline from "./components/AgentTimeline";
import ApprovalGate from "./components/ApprovalGate";
import ReportViewer from "./components/ReportViewer";

/**
 * History view — lists past research sessions.
 */
function HistoryView({ onSelect }) {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.listSessions()
      .then((data) => setSessions(data.sessions || []))
      .catch(() => setSessions([]))
      .finally(() => setLoading(false));
  }, []);

  const statusColors = {
    approved: "text-accent-emerald",
    awaiting_approval: "text-accent-amber",
    error: "text-accent-rose",
  };

  return (
    <div className="animate-fade-in max-w-3xl mx-auto">
      <h2 className="text-2xl font-bold mb-6">Research History</h2>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="glass rounded-2xl p-5 animate-shimmer h-20" />
          ))}
        </div>
      ) : sessions.length === 0 ? (
        <div className="glass rounded-2xl p-12 text-center">
          <p className="text-4xl mb-3">📭</p>
          <p className="text-text-secondary">No research sessions yet</p>
          <p className="text-text-muted text-sm mt-1">
            Start your first research to see it here
          </p>
        </div>
      ) : (
        <div className="space-y-3 stagger-enter">
          {sessions.map((s) => (
            <button
              key={s.session_id}
              onClick={() => onSelect(s.session_id)}
              className="w-full glass rounded-2xl p-5 text-left hover:bg-glass-hover transition-all cursor-pointer group"
            >
              <div className="flex items-center justify-between">
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-text-primary group-hover:text-accent-violet transition-colors truncate">
                    {s.topic}
                  </h3>
                  <p className="text-xs text-text-muted mt-1">
                    {new Date(s.created_at).toLocaleString()}
                  </p>
                </div>
                <span className={`text-sm font-medium ${statusColors[s.status] || "text-text-muted"}`}>
                  {s.status}
                </span>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

/**
 * Main App — routes between views based on research state.
 */
export default function App() {
  const research = useResearch();
  const [view, setView] = useState("home"); // home | processing | approval | report | history

  // Auto-route based on research status
  useEffect(() => {
    switch (research.status) {
      case "idle":
        // Don't override if user is on history
        if (view !== "history") setView("home");
        break;
      case "starting":
      case "researching":
      case "analyzing":
      case "writing":
      case "fact_checking":
      case "revising":
        setView("processing");
        break;
      case "awaiting_approval":
        setView("approval");
        break;
      case "approved":
        setView("report");
        break;
      case "error":
        // Stay on current view to show error
        break;
      default:
        break;
    }
  }, [research.status]);

  const handleNavigate = (target) => {
    if (target === "home") {
      if (research.status === "idle" || research.status === "approved" || research.status === "error") {
        research.resetSession();
      }
      setView("home");
    } else {
      setView(target);
    }
  };

  const handleHistorySelect = async (sessionId) => {
    try {
      const data = await api.recoverSession(sessionId);
      // This is a read-only view of a past session
      if (data.final_report || data.draft_report) {
        research.resetSession();
        setView("report");
        // We'll show the report directly
        window.__viewReport = data.final_report || data.draft_report;
        window.__viewTopic = data.topic;
      }
    } catch {
      // ignore
    }
  };

  return (
    <Layout onNavigate={handleNavigate} currentView={view}>
      {/* Error banner */}
      {research.errors.length > 0 && (
        <div className="mb-6 p-4 rounded-2xl bg-accent-rose/10 border border-accent-rose/30 animate-fade-in">
          <div className="flex items-center gap-2 text-accent-rose font-medium mb-1">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
            Error
          </div>
          <p className="text-sm text-text-secondary">{research.errors[research.errors.length - 1]}</p>
        </div>
      )}

      {/* Views */}
      {view === "home" && (
        <TopicInput
          onSubmit={research.startResearch}
          isLoading={research.isLoading}
        />
      )}

      {view === "processing" && (
        <AgentTimeline
          currentAgent={research.currentAgent || ""}
          agentLogs={research.agentLogs}
          subtasks={research.subtasks}
          rawResearchCount={0}
          topic={research.topic}
        />
      )}

      {view === "approval" && (
        <ApprovalGate
          draftReport={research.draftReport}
          factCheckResults={research.factCheckResults}
          onApprove={research.approveReport}
          onReject={research.rejectReport}
          isLoading={research.isLoading}
        />
      )}

      {view === "report" && (
        <div>
          <ReportViewer
            report={research.finalReport || research.draftReport || window.__viewReport || ""}
            title={research.topic || window.__viewTopic || "Research Report"}
          />
          <div className="mt-8 text-center">
            <button
              onClick={() => {
                research.resetSession();
                window.__viewReport = null;
                window.__viewTopic = null;
                setView("home");
              }}
              className="px-8 py-3 rounded-xl glass text-text-secondary hover:text-text-primary hover:bg-glass-hover transition-all cursor-pointer font-medium"
            >
              ← Start New Research
            </button>
          </div>
        </div>
      )}

      {view === "history" && (
        <HistoryView onSelect={handleHistorySelect} />
      )}
    </Layout>
  );
}
