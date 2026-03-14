"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/ui/app-shell";
import { MetricCard } from "@/components/ui/metric-card";

type UserRow = { id: string; email: string; role: string; active: boolean };

export default function AdminPage() {
  const [users, setUsers] = useState<UserRow[]>([]);
  const [usage, setUsage] = useState<{ analysis_jobs: number } | null>(null);

  useEffect(() => {
    apiFetch<UserRow[]>("/admin/users").then(setUsers).catch(() => setUsers([]));
    apiFetch<{ analysis_jobs: number }>("/admin/usage").then(setUsage).catch(() => setUsage(null));
  }, []);

  return (
    <AppShell title="Admin Panel" subtitle="Observe tenant-level usage, users, and operations.">
      <div className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Users" value={users.length} hint="Registered tenant members" />
        <MetricCard label="Analysis Jobs" value={usage?.analysis_jobs ?? 0} hint="Total analysis runs" />
      </div>
      <section className="glass-panel mt-6 p-4">
        <h2 className="font-display text-xl font-semibold text-slate-100">Tenant Users</h2>
        <table className="mt-4 w-full text-left text-sm text-slate-300">
          <thead><tr className="border-b border-white/10"><th className="p-2">Email</th><th className="p-2">Role</th><th className="p-2">Active</th></tr></thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-b border-white/5"><td className="p-2 text-slate-100">{u.email}</td><td className="p-2">{u.role}</td><td className="p-2">{u.active ? "Yes" : "No"}</td></tr>
            ))}
          </tbody>
        </table>
      </section>
    </AppShell>
  );
}
