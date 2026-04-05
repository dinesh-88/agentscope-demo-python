"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useMemo, useRef, useState } from "react";
import { AnalyzeResult } from "@/components/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";
const PIPELINE_STEPS = [
  "ingestion_agent",
  "analysis_agent",
  "visualization_agent",
  "narrator_agent",
  "critic_agent",
] as const;

function parseCsv(csvText: string): Record<string, string | number>[] {
  const lines = csvText.trim().split(/\r?\n/);
  if (lines.length < 2) return [];

  const headers = lines[0].split(",").map((h) => h.trim());
  return lines.slice(1).map((line) => {
    const values = line.split(",").map((v) => v.trim());
    return headers.reduce<Record<string, string | number>>((acc, header, idx) => {
      const raw = values[idx] ?? "";
      const asNum = Number(raw);
      acc[header] = Number.isFinite(asNum) && raw !== "" ? asNum : raw;
      return acc;
    }, {});
  });
}

export default function HomePage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [prompt, setPrompt] = useState("What drove revenue changes over time?");
  const [simulateFailure, setSimulateFailure] = useState(false);
  const [tracingMode, setTracingMode] = useState<"sdk_native" | "wrapped">("sdk_native");
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const progressTimer = useRef<ReturnType<typeof setInterval> | null>(null);

  const canRun = useMemo(() => !!file && prompt.trim().length > 0 && !loading, [file, prompt, loading]);
  const activeStepIndex = Math.min(
    PIPELINE_STEPS.length - 1,
    Math.max(0, Math.floor((progress / 100) * PIPELINE_STEPS.length))
  );

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    setProgress(5);
    setError(null);
    if (progressTimer.current) clearInterval(progressTimer.current);
    progressTimer.current = setInterval(() => {
      setProgress((prev) => (prev >= 92 ? prev : prev + 3));
    }, 350);

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("prompt", prompt);
      formData.append("simulate_failure", String(simulateFailure));

      const csvText = await file.text();
      const chartData = parseCsv(csvText);

      const endpoint = tracingMode === "wrapped" ? "/analyze_wrapped" : "/analyze";
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || "Failed to analyze CSV.");
      }

      const result = (await res.json()) as AnalyzeResult;
      setProgress(100);
      sessionStorage.setItem("analysis_result", JSON.stringify(result));
      sessionStorage.setItem("analysis_chart_data", JSON.stringify(chartData));
      router.push("/results");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unexpected error.");
    } finally {
      if (progressTimer.current) {
        clearInterval(progressTimer.current);
        progressTimer.current = null;
      }
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-4xl items-center p-6 sm:p-10">
      <section className="w-full rounded-2xl border border-slate-200 bg-panel p-6 shadow-md sm:p-8">
        <h1 className="text-2xl font-bold tracking-tight text-ink sm:text-3xl">AI Data Analyst - Multi-Agent Pipeline</h1>
        <p className="mt-2 text-sm text-muted">
          Upload CSV, ask a question, and run an observable six-agent pipeline inspired by AgentScope.
        </p>

        <form onSubmit={onSubmit} className="mt-6 space-y-5">
          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">CSV file</label>
            <input
              type="file"
              accept=".csv"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
              className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
            />
            <a href="/sample_revenue.csv" className="mt-2 inline-block text-xs text-accent underline">
              Download sample CSV
            </a>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Question</label>
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              rows={4}
              className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
              placeholder="Ask about trends, anomalies, or correlations"
            />
          </div>

          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input
              type="checkbox"
              checked={simulateFailure}
              onChange={(e) => setSimulateFailure(e.target.checked)}
            />
            Simulate failure mode (`?simulate_failure=true` behavior)
          </label>

          <div className="space-y-2">
            <p className="text-sm font-medium text-slate-700">Tracing mode</p>
            <label className="flex items-center gap-2 text-sm text-slate-700">
              <input
                type="radio"
                name="tracing_mode"
                checked={tracingMode === "sdk_native"}
                onChange={() => setTracingMode("sdk_native")}
              />
              SDK-native multi-agent tracing (`/analyze`)
            </label>
            <label className="flex items-center gap-2 text-sm text-slate-700">
              <input
                type="radio"
                name="tracing_mode"
                checked={tracingMode === "wrapped"}
                onChange={() => setTracingMode("wrapped")}
              />
              Wrapped orchestration tracing (`/analyze_wrapped`)
            </label>
          </div>

          <button
            type="submit"
            disabled={!canRun}
            className="rounded-lg bg-accent px-5 py-2.5 text-sm font-semibold text-white"
          >
            {loading ? "Running pipeline..." : "Run Multi-Agent Analysis"}
          </button>

          {error ? <p className="text-sm font-medium text-danger">{error}</p> : null}

          {loading ? (
            <div className="space-y-2 rounded-lg border border-slate-200 bg-slate-50 p-3">
              <div className="flex items-center justify-between text-xs text-slate-600">
                <span>Pipeline progress</span>
                <span>{Math.min(100, progress)}%</span>
              </div>
              <div className="h-2 rounded-full bg-slate-200">
                <div
                  className="h-2 rounded-full bg-accent transition-all duration-300"
                  style={{ width: `${Math.min(100, progress)}%` }}
                />
              </div>
              <p className="text-xs text-slate-600">
                Active stage: <span className="font-medium text-slate-800">{PIPELINE_STEPS[activeStepIndex]}</span>
              </p>
            </div>
          ) : null}
        </form>
      </section>
    </main>
  );
}
