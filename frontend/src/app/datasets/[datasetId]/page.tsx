"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { apiFetch } from "@/lib/api";
import { SimpleChart } from "@/components/charts/simple-chart";
import { ChatBox } from "@/components/chat/chat-box";

type Insight = {
  summary: string;
  key_insights: string[];
  warnings: string[];
  opportunities: string[];
  recommendations: string[];
};

type ChartRow = {
  id: string;
  chart_type: "bar" | "pie";
  title: string;
  spec: { labels: string[]; datasets: { label: string; data: number[] }[] };
};

export default function DatasetDetailPage() {
  const params = useParams<{ datasetId: string }>();
  const datasetId = params.datasetId;

  const [insight, setInsight] = useState<Insight | null>(null);
  const [charts, setCharts] = useState<ChartRow[]>([]);

  useEffect(() => {
    apiFetch<Insight>(`/datasets/${datasetId}/insights`).then(setInsight).catch(() => setInsight(null));
    apiFetch<ChartRow[]>(`/datasets/${datasetId}/charts`).then(setCharts).catch(() => setCharts([]));
  }, [datasetId]);

  return (
    <main className="mx-auto max-w-6xl px-6 py-8">
      <h1 className="font-display text-3xl font-semibold">Dataset Analysis</h1>

      <section className="card mt-6 p-4">
        <h2 className="font-display text-xl font-semibold">Insights</h2>
        <p className="mt-2 text-slate-700">{insight?.summary ?? "Run analysis to generate insights."}</p>
      </section>

      <section className="mt-6 grid gap-4 md:grid-cols-2">
        {charts.map((chart) => (
          <div key={chart.id} className="card p-4">
            <h3 className="mb-3 font-semibold">{chart.title}</h3>
            <SimpleChart chartType={chart.chart_type} spec={chart.spec} />
          </div>
        ))}
      </section>

      <section className="mt-6">
        <ChatBox datasetId={datasetId} />
      </section>
    </main>
  );
}
