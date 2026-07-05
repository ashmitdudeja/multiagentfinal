import { useState } from "react";

const SUGGESTED_TOPICS = [
  "Impact of AI on healthcare diagnostics in 2025",
  "Electric vehicle market trends and adoption barriers",
  "Remote work productivity: myths vs research data",
  "Quantum computing commercial applications timeline",
  "Climate tech startup funding landscape 2024-2025",
];

/**
 * Premium research topic input with glowing border, suggestion chips, and CTA.
 */
export default function TopicInput({ onSubmit, isLoading }) {
  const [topic, setTopic] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (topic.trim() && !isLoading) {
      onSubmit(topic.trim());
    }
  };

  return (
    <div className="animate-fade-in">
      {/* Hero */}
      <div className="text-center mb-12">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full glass text-xs font-medium text-accent-violet mb-6">
          <span className="w-2 h-2 rounded-full bg-accent-emerald animate-pulse" />
          Multi-Agent Research System
        </div>
        <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold mb-4 leading-tight">
          Research <span className="gradient-text">any topic</span>
          <br />in minutes, not hours
        </h1>
        <p className="text-text-secondary text-lg max-w-2xl mx-auto">
          4 specialized AI agents collaborate to research, analyze, write, and fact-check
          a professional report — with human-in-the-loop approval.
        </p>
      </div>

      {/* Input form */}
      <form onSubmit={handleSubmit} className="max-w-3xl mx-auto mb-8">
        <div className="relative group">
          {/* Glowing border effect */}
          <div className="absolute -inset-0.5 bg-gradient-to-r from-accent-violet to-accent-cyan rounded-2xl opacity-0 group-focus-within:opacity-100 blur transition-opacity duration-500" />

          <div className="relative glass rounded-2xl p-2">
            <div className="flex gap-2">
              <input
                type="text"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="Enter a research topic…"
                className="flex-1 bg-transparent px-4 py-4 text-lg text-text-primary placeholder-text-muted outline-none"
                disabled={isLoading}
                id="topic-input"
                autoFocus
              />
              <button
                type="submit"
                disabled={!topic.trim() || isLoading}
                className="px-8 py-4 rounded-xl font-semibold text-white transition-all cursor-pointer
                  bg-gradient-to-r from-accent-violet to-accent-cyan
                  hover:shadow-lg hover:shadow-accent-violet/25 hover:scale-[1.02]
                  active:scale-[0.98]
                  disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 disabled:hover:shadow-none"
                id="start-research-btn"
              >
                {isLoading ? (
                  <div className="flex items-center gap-2">
                    <svg className="w-5 h-5 animate-spin-slow" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                    Starting…
                  </div>
                ) : (
                  <div className="flex items-center gap-2">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                    Research
                  </div>
                )}
              </button>
            </div>
          </div>
        </div>
      </form>

      {/* Suggestion chips */}
      <div className="max-w-3xl mx-auto">
        <p className="text-text-muted text-sm mb-3 text-center">Try a suggested topic:</p>
        <div className="flex flex-wrap gap-2 justify-center stagger-enter">
          {SUGGESTED_TOPICS.map((suggestion) => (
            <button
              key={suggestion}
              onClick={() => setTopic(suggestion)}
              className="px-4 py-2 rounded-xl glass text-sm text-text-secondary
                hover:text-text-primary hover:bg-glass-hover
                transition-all cursor-pointer hover:scale-[1.02]"
            >
              {suggestion}
            </button>
          ))}
        </div>
      </div>

      {/* Feature cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-16 max-w-5xl mx-auto stagger-enter">
        {[
          { icon: "🎯", title: "Orchestrator", desc: "Breaks topic into subtasks" },
          { icon: "🔍", title: "Researcher", desc: "Parallel web search" },
          { icon: "📊", title: "Analyst", desc: "Extracts key insights" },
          { icon: "✅", title: "Fact-Checker", desc: "Validates every claim" },
        ].map(({ icon, title, desc }) => (
          <div key={title} className="glass rounded-2xl p-5 text-center hover:bg-glass-hover transition-all group">
            <div className="text-3xl mb-3 group-hover:scale-110 transition-transform">{icon}</div>
            <h3 className="font-semibold text-text-primary mb-1">{title}</h3>
            <p className="text-sm text-text-muted">{desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
