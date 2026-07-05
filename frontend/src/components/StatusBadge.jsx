/**
 * Animated status badge with color-coded states.
 */
const STATUS_CONFIG = {
  pending: {
    color: "bg-text-muted/20 text-text-muted",
    dot: "bg-text-muted",
    label: "Pending",
  },
  started: {
    color: "bg-accent-amber/20 text-accent-amber",
    dot: "bg-accent-amber animate-pulse",
    label: "In Progress",
  },
  active: {
    color: "bg-accent-violet/20 text-accent-violet",
    dot: "bg-accent-violet animate-pulse",
    label: "Active",
  },
  completed: {
    color: "bg-accent-emerald/20 text-accent-emerald",
    dot: "bg-accent-emerald",
    label: "Done",
  },
  error: {
    color: "bg-accent-rose/20 text-accent-rose",
    dot: "bg-accent-rose",
    label: "Error",
  },
};

export default function StatusBadge({ status = "pending", label }) {
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.pending;
  const displayLabel = label || config.label;

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${config.color}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${config.dot}`} />
      {displayLabel}
    </span>
  );
}
