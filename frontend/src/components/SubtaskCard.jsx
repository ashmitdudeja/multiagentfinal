/**
 * Subtask card — shows individual subtask with status indicator.
 */
export default function SubtaskCard({ subtask, index, isCompleted, sourcesCount }) {
  return (
    <div className={`glass rounded-xl p-4 transition-all ${isCompleted ? "border-accent-emerald/30" : ""}`}>
      <div className="flex items-start gap-3">
        {/* Index circle */}
        <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
          isCompleted
            ? "bg-accent-emerald/20 text-accent-emerald"
            : "bg-accent-violet/20 text-accent-violet animate-pulse"
        }`}>
          {isCompleted ? "✓" : index + 1}
        </div>

        <div className="flex-1 min-w-0">
          <p className="text-sm text-text-primary leading-relaxed">{subtask}</p>
          {sourcesCount > 0 && (
            <p className="text-xs text-text-muted mt-1.5">
              {sourcesCount} source{sourcesCount !== 1 ? "s" : ""} found
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
