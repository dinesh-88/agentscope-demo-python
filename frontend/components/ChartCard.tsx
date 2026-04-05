"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ChartSpec } from "./types";

type Props = {
  chart: ChartSpec;
  data: Record<string, string | number>[];
};

export default function ChartCard({ chart, data }: Props) {
  if (data.length === 0) {
    return <div className="rounded-xl border border-slate-200 bg-white p-4 text-sm text-slate-500">No chart data available.</div>;
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 text-sm font-semibold text-slate-700">
        {chart.type.toUpperCase()} chart: {chart.y} by {chart.x}
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          {chart.type === "line" ? (
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey={chart.x} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey={chart.y} stroke="#0f766e" strokeWidth={2} />
            </LineChart>
          ) : (
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey={chart.x} />
              <YAxis />
              <Tooltip />
              <Bar dataKey={chart.y} fill="#0f766e" />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}
