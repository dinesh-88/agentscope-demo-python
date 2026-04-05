export type ChartSpec = {
  type: "line" | "bar";
  x: string;
  y: string;
};

export type AnalyzeResult = {
  insights: string[];
  summary: string;
  charts: ChartSpec[];
  trace_id: string;
  debug_url?: string;
  critic_issues?: string[];
  agent_confidence?: Record<string, number>;
  comparison?: {
    previous_trace_id: string;
    insight_count_delta: number;
    summary_changed: boolean;
  } | null;
  orchestration_mode?: "sdk_native" | "wrapped";
};
