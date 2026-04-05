"use client";

type Props = {
  confidence?: Record<string, number>;
};

const AGENTS = [
  "ingestion_agent",
  "analysis_agent",
  "visualization_agent",
  "narrator_agent",
  "critic_agent",
] as const;

function getNodeTone(confidence: number | undefined): string {
  if (confidence === undefined) return "border-slate-300 bg-white text-slate-700";
  if (confidence >= 0.85) return "border-emerald-300 bg-emerald-50 text-emerald-900";
  if (confidence >= 0.7) return "border-amber-300 bg-amber-50 text-amber-900";
  return "border-rose-300 bg-rose-50 text-rose-900";
}

export default function AgentFlowGraph({ confidence }: Props) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 className="text-lg font-semibold text-ink">Agent Workflow Graph</h2>
      <p className="mt-1 text-sm text-slate-600">How agents run in sequence for this analysis.</p>

      <div className="mt-4 flex flex-wrap items-center gap-2">
        {AGENTS.map((agent, idx) => {
          const value = confidence?.[agent];
          return (
            <div key={agent} className="flex items-center gap-2">
              <div className={`rounded-lg border px-3 py-2 text-xs ${getNodeTone(value)}`}>
                <p className="font-semibold">{agent}</p>
                <p>{value !== undefined ? `${Math.round(value * 100)}% confidence` : "confidence n/a"}</p>
              </div>
              {idx < AGENTS.length - 1 ? <span className="text-slate-400">-&gt;</span> : null}
            </div>
          );
        })}
      </div>
    </div>
  );
}
