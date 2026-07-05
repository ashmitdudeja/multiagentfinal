import StatusBadge from "./StatusBadge";
import SubtaskCard from "./SubtaskCard";

/**
 * Agent pipeline icons and metadata.
 */
const AGENT_PIPELINE = [
  {
    key: "orchestrator",
    icon: "🎯",
    label: "Orchestrator",
    desc: "Breaking topic into subtasks",
    color: "accent-violet",
  },
  {
    key: "researcher",
    icon: "🔍",
    label: "Researcher",
    desc: "Searching the web in parallel",
    color: "accent-cyan",
  },
  {
    key: "analyst",
    icon: "📊",
    label: "Analyst",
    desc: "Extracting key insights",
    color: "accent-emerald",
  },
  {
    key: "writer",
    icon: "✍️",
    label: "Writer",
    desc: "Compiling research report",
    color: "accent-amber",
  },
  {
    key: "fact_checker",
    icon: "✅",
    label: "Fact-Checker",
    desc: "Validating every claim",
    color: "accent-rose",
  },
  {
    key: "human_approval",
    icon: "🚦",
    label: "Human Review",
    desc: "Awaiting your approval",
    color: "accent-violet",
  },
];

function getAgentStatus(agentKey, currentAgent, agentLogs) {
  const hasCompleted = agentLogs.some(
    (l) => l.agent === agentKey && l.status === "completed"
  );
  if (hasCompleted) return "completed";
  if (currentAgent === agentKey) return "active";

  // For researcher, check if any researcher log exists
  if (agentKey === "researcher") {
    const hasStarted = agentLogs.some((l) => l.agent === "researcher");
    if (hasStarted) return "active";
  }

  return "pending";
}

/**
 * Vertical timeline showing each agent's progress through the pipeline.
 */
export default function AgentTimeline({
  currentAgent,
  agentLogs,
  subtasks,
  rawResearchCount,
  topic,
}) {
  // Count researcher completions for subtask display
  const researcherLogs = agentLogs.filter(
    (l) => l.agent === "researcher" && l.status === "completed"
  );

  return (
    <div className="animate-fade-in">
      {/* Header */}
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold mb-2">
          Researching: <span className="gradient-text">{topic}</span>
        </h2>
        <p className="text-text-secondary">
          AI agents are working together to produce your report
        </p>
      </div>

      {/* Pipeline timeline */}
      <div className="max-w-2xl mx-auto">
        <div className="space-y-1">
          {AGENT_PIPELINE.map((agent, idx) => {
            const status = getAgentStatus(agent.key, currentAgent, agentLogs);
            const isLast = idx === AGENT_PIPELINE.length - 1;

            // Get relevant logs for this agent
            const logs = agentLogs.filter((l) => l.agent === agent.key);

            return (
              <div key={agent.key} className="relative">
                {/* Connector line */}
                {!isLast && (
                  <div className="absolute left-6 top-14 w-0.5 h-6 bg-surface-600" />
                )}

                <div
                  className={`glass rounded-2xl p-4 transition-all ${
                    status === "active"
                      ? "animate-pulse-glow border-accent-violet/30"
                      : ""
                  }`}
                >
                  <div className="flex items-center gap-4">
                    {/* Agent icon */}
                    <div
                      className={`w-12 h-12 rounded-xl flex items-center justify-center text-xl shrink-0 ${
                        status === "completed"
                          ? "bg-accent-emerald/20"
                          : status === "active"
                          ? `bg-${agent.color}/20`
                          : "bg-surface-700"
                      }`}
                    >
                      {status === "completed" ? (
                        <svg
                          className="w-6 h-6 text-accent-emerald"
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M5 13l4 4L19 7"
                          />
                        </svg>
                      ) : status === "active" ? (
                        <span className="animate-pulse">{agent.icon}</span>
                      ) : (
                        <span className="opacity-40">{agent.icon}</span>
                      )}
                    </div>

                    {/* Agent info */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-0.5">
                        <h3
                          className={`font-semibold ${
                            status === "pending"
                              ? "text-text-muted"
                              : "text-text-primary"
                          }`}
                        >
                          {agent.label}
                        </h3>
                        <StatusBadge status={status} />
                      </div>
                      <p className="text-sm text-text-muted">{agent.desc}</p>

                      {/* Agent-specific log messages */}
                      {logs.length > 0 && (
                        <div className="mt-2 space-y-1">
                          {logs.map((log, i) => (
                            <p
                              key={i}
                              className="text-xs text-text-secondary bg-surface-800/50 px-3 py-1.5 rounded-lg"
                            >
                              {log.message}
                            </p>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Subtask cards (shown for researcher) */}
                  {agent.key === "researcher" &&
                    subtasks.length > 0 &&
                    status !== "pending" && (
                      <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-2 stagger-enter">
                        {subtasks.map((subtask, i) => {
                          const matchingLog = researcherLogs.find((l) =>
                            l.message.includes(subtask.slice(0, 30))
                          );
                          return (
                            <SubtaskCard
                              key={i}
                              subtask={subtask}
                              index={i}
                              isCompleted={!!matchingLog}
                              sourcesCount={0}
                            />
                          );
                        })}
                      </div>
                    )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
