"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

type Profile = { email: string; full_name: string; role: string };

export default function SettingsPage() {
  const [profile, setProfile] = useState<Profile | null>(null);

  useEffect(() => {
    apiFetch<Profile>("/auth/me").then(setProfile).catch(() => setProfile(null));
  }, []);

  return (
    <main className="mx-auto max-w-3xl px-6 py-10">
      <h1 className="font-display text-3xl font-semibold">Settings</h1>
      <section className="card mt-6 p-5">
        <h2 className="font-display text-xl font-semibold">Profile</h2>
        <dl className="mt-4 grid gap-2 text-sm">
          <div><dt className="font-medium">Name</dt><dd>{profile?.full_name ?? "-"}</dd></div>
          <div><dt className="font-medium">Email</dt><dd>{profile?.email ?? "-"}</dd></div>
          <div><dt className="font-medium">Role</dt><dd>{profile?.role ?? "-"}</dd></div>
        </dl>
      </section>
    </main>
  );
}
