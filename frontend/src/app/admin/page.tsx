"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

type UserRow = { id: string; email: string; role: string; active: boolean };

export default function AdminPage() {
  const [users, setUsers] = useState<UserRow[]>([]);
  const [usage, setUsage] = useState<{ analysis_jobs: number } | null>(null);

  useEffect(() => {
    apiFetch<UserRow[]>("/admin/users").then(setUsers).catch(() => setUsers([]));
    apiFetch<{ analysis_jobs: number }>("/admin/usage").then(setUsage).catch(() => setUsage(null));
  }, []);

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <h1 className="font-display text-3xl font-semibold">Admin Panel</h1>
      <div className="mt-6 grid gap-4 md:grid-cols-3">
        <div className="card p-4"><p className="text-sm text-slate-500">Users</p><p className="text-2xl font-bold">{users.length}</p></div>
        <div className="card p-4"><p className="text-sm text-slate-500">Analysis Jobs</p><p className="text-2xl font-bold">{usage?.analysis_jobs ?? 0}</p></div>
      </div>
      <section className="card mt-6 p-4">
        <h2 className="font-display text-xl font-semibold">Tenant Users</h2>
        <table className="mt-4 w-full text-left text-sm">
          <thead><tr className="border-b"><th className="p-2">Email</th><th className="p-2">Role</th><th className="p-2">Active</th></tr></thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-b"><td className="p-2">{u.email}</td><td className="p-2">{u.role}</td><td className="p-2">{u.active ? "Yes" : "No"}</td></tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}
