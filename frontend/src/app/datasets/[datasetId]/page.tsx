"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { apiFetch } from "@/lib/api";
import { SimpleChart } from "@/components/charts/simple-chart";
import { ChatBox } from "@/components/chat/chat-box";
import { AppShell } from "@/components/ui/app-shell";

type Insight = {
  summary: string;
  key_insights: string[];
  warnings: string[];
  opportunities: string[];
  recommendations: string[];
};

type ChartRow = {
  id: string;
  chart_type: "bar" | "pie" | "line" | "doughnut" | "scatter" | "polarArea";
  title: string;
  spec: {
    labels?: string[];
    datasets: Array<{ label: string; data: number[] | Array<{ x: number; y: number }> }>;
  };
  category?: string;
  priority?: number;
};

type PreviewPayload = {
  columns: string[];
  rows: Record<string, unknown>[];
};

type ProfilePayload = {
  rows?: number;
  columns?: number;
  cleaning_report?: {
    rows_before?: number;
    rows_after?: number;
    outliers_removed?: number;
  };
};

export default function DatasetDetailPage() {
  const params = useParams<{ datasetId: string }>();
  const datasetId = params.datasetId;

  const [insight, setInsight] = useState<Insight | null>(null);
  const [charts, setCharts] = useState<ChartRow[]>([]);
  const [preview, setPreview] = useState<PreviewPayload | null>(null);
  const [profile, setProfile] = useState<ProfilePayload | null>(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("all");
  const [typeFilter, setTypeFilter] = useState("all");

  const loadAll = () => {
    apiFetch<Insight>(`/datasets/${datasetId}/insights`).then(setInsight).catch(() => setInsight(null));
    apiFetch<ChartRow[]>(`/datasets/${datasetId}/charts`).then(setCharts).catch(() => setCharts([]));
    apiFetch<PreviewPayload>(`/datasets/${datasetId}/preview`).then(setPreview).catch(() => setPreview(null));
    apiFetch<ProfilePayload>(`/datasets/${datasetId}/profile`).then(setProfile).catch(() => setProfile(null));
  };

  useEffect(() => {
    loadAll();
  }, [datasetId]);

  const runEda = async () => {
    setRunning(true);
    setError("");
    try {
      await apiFetch(`/datasets/${datasetId}/analyze`, { method: "POST" });
      loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run analysis");
    } finally {
      setRunning(false);
    }
  };

  const importantCharts = [...charts]
    .sort((a, b) => (b.priority ?? 0) - (a.priority ?? 0))
    .slice(0, 6);

  const filteredCharts = charts.filter((chart) => {
    const categoryMatch = categoryFilter === "all" || (chart.category ?? "exploration") === categoryFilter;
    const typeMatch = typeFilter === "all" || chart.chart_type === typeFilter;
    return categoryMatch && typeMatch;
  });

  const categoryOptions = [
    "all",
    "important",
    "trend",
    "distribution",
    "comparative",
    "correlation",
    "composition",
    "exploration",
  ];
  const typeOptions = ["all", "bar", "line", "pie", "doughnut", "scatter", "polarArea"];

  return (
    <AppShell title="Dataset Analysis" subtitle="Insights, visuals, and interactive AI exploration.">
      <section className="glass-panel p-4 md:p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Step 1</p>
            <h2 className="font-display text-xl font-semibold text-slate-100">Run Full EDA</h2>
            <p className="text-sm text-slate-400">Clean data, remove outliers, profile columns, detect anomalies, and generate insights.</p>
          </div>
          <button className="btn-primary" disabled={running} onClick={runEda}>{running ? "Running..." : "Run EDA"}</button>
        </div>
        {error ? <p className="mt-2 text-sm text-red-400">{error}</p> : null}
      </section>

      <section className="glass-panel mt-6 p-4 md:p-5">
        <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Step 2</p>
        <h2 className="font-display text-xl font-semibold text-slate-100">Data Profile and Cleaning</h2>
        <div className="mt-3 grid gap-3 md:grid-cols-4">
          <div className="rounded-xl border border-white/10 bg-white/5 p-3 text-slate-200">Rows: {profile?.rows ?? "-"}</div>
          <div className="rounded-xl border border-white/10 bg-white/5 p-3 text-slate-200">Columns: {profile?.columns ?? "-"}</div>
          <div className="rounded-xl border border-white/10 bg-white/5 p-3 text-slate-200">Before Clean: {profile?.cleaning_report?.rows_before ?? "-"}</div>
          <div className="rounded-xl border border-white/10 bg-white/5 p-3 text-slate-200">Outliers Removed: {profile?.cleaning_report?.outliers_removed ?? "-"}</div>
        </div>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead>
              <tr className="border-b border-white/10">
                {(preview?.columns ?? []).map((col) => (
                  <th key={col} className="p-2">{col}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {(preview?.rows ?? []).slice(0, 5).map((row, idx) => (
                <tr key={idx} className="border-b border-white/5">
                  {(preview?.columns ?? []).map((col) => (
                    <td key={col} className="p-2">{String(row[col] ?? "")}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="glass-panel mt-6 p-4 md:p-5">
        <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Step 3</p>
        <h2 className="font-display text-xl font-semibold text-slate-100">Executive Insight</h2>
        <p className="mt-2 text-slate-300">{insight?.summary ?? "Run analysis to generate insights."}</p>
      </section>

      <section className="mt-6">
        <p className="mb-2 text-xs uppercase tracking-[0.2em] text-cyan-300">Important Visuals First</p>
        <div className="grid gap-4 md:grid-cols-2">
          {importantCharts.map((chart) => (
            <div key={`important-${chart.id}`} className="glass-panel p-4">
              <div className="mb-3 flex items-center justify-between">
                <h3 className="font-semibold text-slate-100">{chart.title}</h3>
                <span className="rounded-full border border-cyan-300/30 bg-cyan-400/10 px-2 py-1 text-xs text-cyan-200">
                  {(chart.category ?? "important").toUpperCase()}
                </span>
              </div>
              <SimpleChart chartType={chart.chart_type} spec={chart.spec} />
            </div>
          ))}
        </div>
      </section>

      <section className="glass-panel mt-6 p-4 md:p-5">
        <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Chart Explorer</p>
        <div className="mt-3 grid gap-3 md:grid-cols-3">
          <select
            className="rounded-xl border border-white/15 bg-white/5 px-3 py-2 text-slate-100"
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
          >
            {categoryOptions.map((c) => (
              <option key={c} value={c} className="bg-slate-900 text-slate-100">{c}</option>
            ))}
          </select>
          <select
            className="rounded-xl border border-white/15 bg-white/5 px-3 py-2 text-slate-100"
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
          >
            {typeOptions.map((t) => (
              <option key={t} value={t} className="bg-slate-900 text-slate-100">{t}</option>
            ))}
          </select>
          <div className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-slate-300">
            Showing {filteredCharts.length} charts
          </div>
        </div>
      </section>

      <section className="mt-6 grid gap-4 md:grid-cols-2">
        {filteredCharts.map((chart) => (
          <div key={chart.id} className="glass-panel p-4">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="font-semibold text-slate-100">{chart.title}</h3>
              <span className="rounded-full border border-white/20 bg-white/5 px-2 py-1 text-xs text-slate-300">
                {(chart.category ?? "exploration").toUpperCase()}
              </span>
            </div>
            <SimpleChart chartType={chart.chart_type} spec={chart.spec} />
          </div>
        ))}
      </section>

      <section className="mt-6">
        <p className="mb-2 text-xs uppercase tracking-[0.2em] text-cyan-300">Step 4</p>
        <ChatBox datasetId={datasetId} />
      </section>
    </AppShell>
  );
}
