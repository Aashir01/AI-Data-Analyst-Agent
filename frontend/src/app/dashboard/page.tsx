"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";

type Dataset = { id: string; name: string; status: string; rows?: number; columns?: number };

export default function DashboardPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);

  useEffect(() => {
    apiFetch<Dataset[]>("/datasets").then(setDatasets).catch(() => setDatasets([]));
  }, []);

  return (
    <main className="mx-auto max-w-6xl px-6 py-8">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="font-display text-3xl font-semibold">Dashboard</h1>
        <Link href="/billing" className="btn-secondary">Manage Plan</Link>
      </div>

      <section className="grid gap-4 md:grid-cols-3">
        <div className="card p-4"><p className="text-sm text-slate-500">Datasets</p><p className="text-2xl font-bold">{datasets.length}</p></div>
        <div className="card p-4"><p className="text-sm text-slate-500">Completed</p><p className="text-2xl font-bold">{datasets.filter((d) => d.status === "completed").length}</p></div>
        <div className="card p-4"><p className="text-sm text-slate-500">Pending</p><p className="text-2xl font-bold">{datasets.filter((d) => d.status !== "completed").length}</p></div>
      </section>

      <section className="card mt-6 p-4">
        <h2 className="font-display text-xl font-semibold">Datasets</h2>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b">
                <th className="p-2">Name</th>
                <th className="p-2">Status</th>
                <th className="p-2">Rows</th>
                <th className="p-2">Columns</th>
                <th className="p-2">Open</th>
              </tr>
            </thead>
            <tbody>
              {datasets.map((d) => (
                <tr key={d.id} className="border-b">
                  <td className="p-2">{d.name}</td>
                  <td className="p-2">{d.status}</td>
                  <td className="p-2">{d.rows ?? "-"}</td>
                  <td className="p-2">{d.columns ?? "-"}</td>
                  <td className="p-2"><Link className="text-emerald-700" href={`/datasets/${d.id}`}>View</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
