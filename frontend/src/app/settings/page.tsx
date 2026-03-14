"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/ui/app-shell";

type Profile = { email: string; full_name: string; role: string };

export default function SettingsPage() {
  const [profile, setProfile] = useState<Profile | null>(null);

  useEffect(() => {
    apiFetch<Profile>("/auth/me").then(setProfile).catch(() => setProfile(null));
  }, []);

  return (
    <AppShell title="Settings" subtitle="Manage account profile and workspace preferences.">
      <section className="glass-panel p-5">
        <h2 className="font-display text-xl font-semibold text-slate-100">Profile</h2>
        <dl className="mt-4 grid gap-3 text-sm text-slate-300">
          <div><dt className="text-slate-400">Name</dt><dd className="text-slate-100">{profile?.full_name ?? "-"}</dd></div>
          <div><dt className="text-slate-400">Email</dt><dd className="text-slate-100">{profile?.email ?? "-"}</dd></div>
          <div><dt className="text-slate-400">Role</dt><dd className="text-slate-100">{profile?.role ?? "-"}</dd></div>
        </dl>
      </section>
    </AppShell>
  );
}
