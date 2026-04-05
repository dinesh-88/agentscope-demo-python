"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import AgentFlowGraph from "@/components/AgentFlowGraph";
import ChartCard from "@/components/ChartCard";
import ConfidencePanel from "@/components/ConfidencePanel";
import { AnalyzeResult } from "@/components/types";

export default function ResultsPage() {
  const [result, setResult] = useState<AnalyzeResult | null>(null);
  const [chartData, setChartData] = useState<Record<string, string | number>[]>([]);

  useEffect(() => {
    const raw = sessionStorage.getItem("analysis_result");
    const rawData = sessionStorage.getItem("analysis_chart_data");

    if (raw) {
      setResult(JSON.parse(raw));
    }
    if (rawData) {
      setChartData(JSON.parse(rawData));
    }
  }, []);

  const hasCriticIssues = useMemo(() => (result?.critic_issues?.length ?? 0) > 0, [result]);

  if (!result) {
    return (
      <main className="mx-auto flex min-h-screen w-full max-w-4xl items-center justify-center p-6">
        <div className="rounded-xl border border-slate-200 bg-white p-8 text-center shadow-sm">
          <p className="text-slate-700">No analysis result found in this session.</p>
          <Link href="/" className="mt-4 inline-block text-sm text-accent underline">
            Go back
          </Link>
        </div>
      </main>
    );
  }

  return (
    <main className="mx-auto w-full max-w-5xl space-y-5 p-6 sm:p-10">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-ink">Analysis Results</h1>
        <p className="mt-1 text-sm text-slate-600">Trace ID: {result.trace_id}</p>
        {result.orchestration_mode ? (
          <p className="mt-1 text-sm text-slate-600">
            Tracing mode:{" "}
            <span className="font-medium text-slate-800">
              {result.orchestration_mode === "wrapped" ? "Wrapped orchestration" : "SDK-native multi-agent"}
            </span>
          </p>
        ) : null}

        <div className="mt-4 flex flex-wrap gap-3">
          <a
            href={result.debug_url || `https://doc.agentscope.io/traces/${result.trace_id}`}
            target="_blank"
            rel="noreferrer"
            className="rounded-lg bg-ink px-4 py-2 text-sm font-medium text-white"
          >
            Debug in AgentScope
          </a>
          <Link href="/" className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700">
            New run
          </Link>
        </div>

        {result.comparison ? (
          <div className="mt-4 rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">
            Compared to last run: insight delta {result.comparison.insight_count_delta >= 0 ? "+" : ""}
            {result.comparison.insight_count_delta}, summary changed: {String(result.comparison.summary_changed)}.
          </div>
        ) : null}
      </div>

      <AgentFlowGraph confidence={result.agent_confidence} />

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-ink">Insights</h2>
        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-700">
          {result.insights.map((insight, idx) => (
            <li key={`${insight}-${idx}`}>{insight}</li>
          ))}
        </ul>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-ink">Summary</h2>
        <p className={`mt-3 whitespace-pre-line text-sm ${hasCriticIssues ? "font-medium text-danger" : "text-slate-700"}`}>
          {result.summary}
        </p>
      </section>

      <section className="space-y-4">
        <h2 className="text-lg font-semibold text-ink">Recommended Charts</h2>
        <div className="grid gap-4 md:grid-cols-2">
          {result.charts.map((chart, idx) => (
            <ChartCard key={`${chart.type}-${chart.x}-${chart.y}-${idx}`} chart={chart} data={chartData} />
          ))}
        </div>
      </section>

      {result.agent_confidence ? <ConfidencePanel confidence={result.agent_confidence} /> : null}
    </main>
  );
}
