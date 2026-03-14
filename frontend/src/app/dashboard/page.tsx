"use client";

import { ChangeEvent, useEffect, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/ui/app-shell";
import { MetricCard } from "@/components/ui/metric-card";
import { useRouter } from "next/navigation";

type Dataset = { id: string; name: string; status: string; rows?: number; columns?: number };

export default function DashboardPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("Business Dataset");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const router = useRouter();

  const loadDatasets = () => {
    apiFetch<Dataset[]>("/datasets").then(setDatasets).catch(() => setDatasets([]));
  };

  useEffect(() => {
    loadDatasets();
  }, []);

  const uploadAndAnalyze = async () => {
    if (!file) {
      setError("Please choose a CSV or Excel file first.");
      return;
    }
    setUploading(true);
    setError("");
    try {
      const form = new FormData();
      form.append("name", name || file.name);
      form.append("description", "Uploaded from dashboard");
      form.append("file", file);

      const upload = await apiFetch<{ dataset_id: string }>("/datasets/upload", {
        method: "POST",
        body: form,
      });

      await apiFetch(`/datasets/${upload.dataset_id}/analyze`, {
        method: "POST",
      });

      loadDatasets();
      router.push(`/datasets/${upload.dataset_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const completed = datasets.filter((d) => d.status === "completed").length;
  const pending = datasets.filter((d) => d.status !== "completed").length;

  return (
    <AppShell title="Analytics Workspace" subtitle="Monitor datasets, trigger analysis, and inspect agent outputs.">
      <div className="mb-4 flex justify-end">
        <Link href="/billing" className="btn-secondary">Manage Plan</Link>
      </div>

      <section className="glass-panel mb-6 p-4 md:p-5">
        <h2 className="font-display text-xl font-semibold text-slate-100">Upload CSV / Excel</h2>
        <p className="mt-1 text-sm text-slate-400">This will run full EDA: cleaning, outlier handling, profiling, visualizations, and insight generation.</p>
        <div className="mt-4 grid gap-3 md:grid-cols-[1fr,1fr,auto]">
          <input
            className="rounded-xl border border-white/15 bg-white/5 px-3 py-2 text-slate-100 placeholder:text-slate-500"
            value={name}
            onChange={(e: ChangeEvent<HTMLInputElement>) => setName(e.target.value)}
            placeholder="Dataset name"
          />
          <input
            className="rounded-xl border border-white/15 bg-white/5 px-3 py-2 text-slate-300"
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={(e: ChangeEvent<HTMLInputElement>) => setFile(e.target.files?.[0] ?? null)}
          />
          <button className="btn-primary" disabled={uploading} onClick={uploadAndAnalyze}>
            {uploading ? "Processing..." : "Upload + Run EDA"}
          </button>
        </div>
        {error ? <p className="mt-2 text-sm text-red-400">{error}</p> : null}
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Datasets" value={datasets.length} hint="Total uploaded datasets" />
        <MetricCard label="Completed" value={completed} hint="Analysis finished" />
        <MetricCard label="Pending" value={pending} hint="Awaiting or in progress" />
      </section>

      <section className="glass-panel mt-6 p-4 md:p-5">
        <h2 className="font-display text-xl font-semibold text-slate-100">Datasets</h2>
        <p className="mt-1 text-sm text-slate-400">Select a dataset to open insights, charts, and chat.</p>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-300">
            <thead>
              <tr className="border-b border-white/10">
                <th className="p-2">Name</th>
                <th className="p-2">Status</th>
                <th className="p-2">Rows</th>
                <th className="p-2">Columns</th>
                <th className="p-2">Open</th>
              </tr>
            </thead>
            <tbody>
              {datasets.map((d) => (
                <tr key={d.id} className="border-b border-white/5">
                  <td className="p-2 text-slate-100">{d.name}</td>
                  <td className="p-2">{d.status}</td>
                  <td className="p-2">{d.rows ?? "-"}</td>
                  <td className="p-2">{d.columns ?? "-"}</td>
                  <td className="p-2"><Link className="text-cyan-300" href={`/datasets/${d.id}`}>View</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </AppShell>
  );
}
