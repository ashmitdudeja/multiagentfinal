import { useState } from "react";
import ReportViewer from "./ReportViewer";

/**
 * Verdict badge colors for each verdict type.
 */
const VERDICT_STYLES = {
  verified: {
    bg: "bg-accent-emerald/15",
    text: "text-accent-emerald",
    border: "border-accent-emerald/30",
    label: "Verified",
  },
  unverified: {
    bg: "bg-accent-amber/15",
    text: "text-accent-amber",
    border: "border-accent-amber/30",
    label: "Unverified",
  },
  disputed: {
    bg: "bg-accent-rose/15",
    text: "text-accent-rose",
    border: "border-accent-rose/30",
    label: "Disputed",
  },
  modified: {
    bg: "bg-accent-cyan/15",
    text: "text-accent-cyan",
    border: "border-accent-cyan/30",
    label: "Modified",
  },
};

function ClaimCard({ verdict: v }) {
  const [expanded, setExpanded] = useState(false);
  const style = VERDICT_STYLES[v.verdict] || VERDICT_STYLES.unverified;

  return (
    <div className={`glass rounded-xl p-4 border ${style.border} transition-all`}>
      {/* Header */}
      <div className="flex items-start justify-between gap-3 mb-2">
        <p className="text-sm text-text-primary flex-1 leading-relaxed">
          "{v.claim}"
        </p>
        <span className={`shrink-0 px-2.5 py-1 rounded-full text-xs font-semibold ${style.bg} ${style.text}`}>
          {style.label}
        </span>
      </div>

      {/* Confidence bar */}
      <div className="flex items-center gap-3 mb-2">
        <div className="flex-1 h-1.5 bg-surface-700 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all duration-500 ${
              v.confidence >= 0.8
                ? "bg-accent-emerald"
                : v.confidence >= 0.5
                ? "bg-accent-amber"
                : "bg-accent-rose"
            }`}
            style={{ width: `${Math.round(v.confidence * 100)}%` }}
          />
        </div>
        <span className="text-xs text-text-muted font-mono w-10 text-right">
          {Math.round(v.confidence * 100)}%
        </span>
      </div>

      {/* Source link */}
      {v.source_url && (
        <a
          href={v.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-xs text-accent-cyan hover:underline truncate block mb-2"
        >
          📎 {v.source_title || v.source_url}
        </a>
      )}

      {/* Expand toggle */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="text-xs text-text-muted hover:text-text-secondary transition-colors cursor-pointer"
      >
        {expanded ? "▾ Hide details" : "▸ Show reasoning"}
      </button>

      {expanded && (
        <div className="mt-3 space-y-2 animate-fade-in">
          <div className="bg-surface-800/50 rounded-lg p-3">
            <p className="text-xs text-text-muted mb-1 font-medium">Reasoning:</p>
            <p className="text-xs text-text-secondary">{v.reasoning}</p>
          </div>
          {v.suggested_fix && (
            <div className="bg-accent-amber/5 border border-accent-amber/20 rounded-lg p-3">
              <p className="text-xs text-accent-amber mb-1 font-medium">Suggested fix:</p>
              <p className="text-xs text-text-secondary">{v.suggested_fix}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

/**
 * Human-in-the-loop approval gate with side-by-side report + fact-check results.
 */
export default function ApprovalGate({
  draftReport,
  factCheckResults,
  onApprove,
  onReject,
  isLoading,
}) {
  const [feedback, setFeedback] = useState("");
  const [activeTab, setActiveTab] = useState("report"); // report | factcheck

  // Stats
  const total = factCheckResults.length;
  const verified = factCheckResults.filter((v) => v.verdict === "verified").length;
  const unverified = factCheckResults.filter((v) => v.verdict === "unverified").length;
  const disputed = factCheckResults.filter((v) => v.verdict === "disputed").length;
  const modified = factCheckResults.filter((v) => v.verdict === "modified").length;
  const avgConfidence = total > 0
    ? factCheckResults.reduce((sum, v) => sum + v.confidence, 0) / total
    : 0;

  return (
    <div className="animate-fade-in">
      {/* Header */}
      <div className="text-center mb-6">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-accent-amber/15 text-accent-amber text-sm font-medium mb-4">
          <span className="w-2 h-2 rounded-full bg-accent-amber animate-pulse" />
          Awaiting Your Review
        </div>
        <h2 className="text-2xl font-bold">Review the Research Report</h2>
        <p className="text-text-secondary mt-1">
          Check the fact-check results and approve or request changes
        </p>
      </div>

      {/* Summary stats bar */}
      <div className="glass rounded-2xl p-4 mb-6 flex flex-wrap items-center justify-center gap-4 text-sm">
        <span className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-accent-emerald" />
          <span className="text-text-secondary">{verified} verified</span>
        </span>
        <span className="text-surface-500">·</span>
        <span className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-accent-amber" />
          <span className="text-text-secondary">{unverified} unverified</span>
        </span>
        <span className="text-surface-500">·</span>
        <span className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-accent-rose" />
          <span className="text-text-secondary">{disputed} disputed</span>
        </span>
        {modified > 0 && (
          <>
            <span className="text-surface-500">·</span>
            <span className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-accent-cyan" />
              <span className="text-text-secondary">{modified} modified</span>
            </span>
          </>
        )}
        <span className="text-surface-500">—</span>
        <span className="font-semibold text-text-primary">
          {Math.round(avgConfidence * 100)}% avg confidence
        </span>
      </div>

      {/* Tab switcher */}
      <div className="flex gap-1 mb-4 glass rounded-xl p-1 max-w-md mx-auto">
        {[
          { key: "report", label: "📄 Report" },
          { key: "factcheck", label: `✅ Fact-Check (${total})` },
        ].map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setActiveTab(key)}
            className={`flex-1 py-2.5 rounded-lg text-sm font-medium transition-all cursor-pointer ${
              activeTab === key
                ? "bg-accent-violet/20 text-accent-violet"
                : "text-text-secondary hover:text-text-primary"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="mb-6">
        {activeTab === "report" ? (
          <ReportViewer report={draftReport} title="Draft Report" />
        ) : (
          <div className="space-y-3 stagger-enter">
            {factCheckResults.map((v, i) => (
              <ClaimCard key={i} verdict={v} />
            ))}
            {factCheckResults.length === 0 && (
              <div className="glass rounded-2xl p-8 text-center text-text-muted">
                No fact-check results yet
              </div>
            )}
          </div>
        )}
      </div>

      {/* Approval actions */}
      <div className="glass rounded-2xl p-6 max-w-2xl mx-auto">
        <label className="block text-sm font-medium text-text-secondary mb-2">
          Feedback (optional for approval, required for rejection):
        </label>
        <textarea
          value={feedback}
          onChange={(e) => setFeedback(e.target.value)}
          placeholder="Add feedback for the writer if rejecting…"
          className="w-full bg-surface-800 border border-glass-border rounded-xl px-4 py-3 text-text-primary placeholder-text-muted outline-none focus:border-accent-violet/50 transition-colors resize-none h-24"
          id="approval-feedback"
        />

        <div className="flex gap-3 mt-4">
          <button
            onClick={() => onApprove(feedback)}
            disabled={isLoading}
            className="flex-1 py-3 rounded-xl font-semibold text-white cursor-pointer
              bg-gradient-to-r from-accent-emerald to-accent-cyan
              hover:shadow-lg hover:shadow-accent-emerald/25 hover:scale-[1.01]
              active:scale-[0.99] transition-all
              disabled:opacity-50 disabled:cursor-not-allowed"
            id="approve-btn"
          >
            {isLoading ? "Processing…" : "✓ Approve Report"}
          </button>
          <button
            onClick={() => {
              if (!feedback.trim()) {
                setFeedback("Please improve the report.");
              }
              onReject(feedback || "Please improve the report.");
            }}
            disabled={isLoading}
            className="flex-1 py-3 rounded-xl font-semibold cursor-pointer
              border border-accent-rose/30 text-accent-rose
              hover:bg-accent-rose/10 hover:scale-[1.01]
              active:scale-[0.99] transition-all
              disabled:opacity-50 disabled:cursor-not-allowed"
            id="reject-btn"
          >
            {isLoading ? "Processing…" : "✗ Reject & Revise"}
          </button>
        </div>
      </div>
    </div>
  );
}
