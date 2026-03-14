"use client";

import { ChangeEvent, FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch, setAuthToken } from "@/lib/api";
import Link from "next/link";

export default function SignupPage() {
  const [form, setForm] = useState({ email: "", password: "", full_name: "", tenant_name: "" });
  const [error, setError] = useState("");
  const router = useRouter();

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const res = await apiFetch<{ access_token: string }>("/auth/signup", {
        method: "POST",
        body: JSON.stringify(form),
      });
      setAuthToken(res.access_token);
      router.push("/dashboard");
    } catch (err) {
      setError(String(err));
    }
  };

  return (
    <main className="mx-auto flex min-h-screen max-w-md items-center px-6">
      <form onSubmit={submit} className="glass-panel w-full p-6 md:p-7">
        <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Launch Workspace</p>
        <h1 className="font-display text-3xl font-semibold text-slate-100">Create account</h1>
        <p className="mt-2 text-sm text-slate-400">Start your AI-powered analytics stack in less than a minute.</p>
        <div className="mt-4 space-y-3">
          <input className="w-full rounded-xl border border-white/15 bg-white/5 p-3 text-slate-100 placeholder:text-slate-500" placeholder="Full name" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, full_name: e.target.value }))} />
          <input className="w-full rounded-xl border border-white/15 bg-white/5 p-3 text-slate-100 placeholder:text-slate-500" placeholder="Organization" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, tenant_name: e.target.value }))} />
          <input className="w-full rounded-xl border border-white/15 bg-white/5 p-3 text-slate-100 placeholder:text-slate-500" placeholder="Email" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, email: e.target.value }))} />
          <input className="w-full rounded-xl border border-white/15 bg-white/5 p-3 text-slate-100 placeholder:text-slate-500" placeholder="Password" type="password" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, password: e.target.value }))} />
          {error ? <p className="text-sm text-red-600">{error}</p> : null}
          <button className="btn-primary w-full">Sign Up</button>
          <p className="text-center text-sm text-slate-400">
            Already have an account? <Link href="/login" className="text-cyan-300">Sign in</Link>
          </p>
        </div>
      </form>
    </main>
  );
}
