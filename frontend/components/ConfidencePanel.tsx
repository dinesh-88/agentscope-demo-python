"use client";

type Props = {
  confidence: Record<string, number>;
};

export default function ConfidencePanel({ confidence }: Props) {
  const entries = Object.entries(confidence || {});
  if (entries.length === 0) return null;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <h3 className="mb-3 text-base font-semibold text-ink">Agent Confidence</h3>
      <div className="space-y-3">
        {entries.map(([agent, value]) => (
          <div key={agent}>
            <div className="mb-1 flex items-center justify-between text-sm text-slate-700">
              <span>{agent}</span>
              <span>{Math.round(value * 100)}%</span>
            </div>
            <div className="h-2 rounded-full bg-slate-200">
              <div
                className="h-2 rounded-full bg-accent"
                style={{ width: `${Math.max(0, Math.min(100, value * 100))}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
