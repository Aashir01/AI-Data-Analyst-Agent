"use client";

import { ChangeEvent, FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch, setAuthToken } from "@/lib/api";
import Link from "next/link";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const router = useRouter();

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const res = await apiFetch<{ access_token: string }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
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
        <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Welcome Back</p>
        <h1 className="font-display text-3xl font-semibold text-slate-100">Sign In</h1>
        <p className="mt-2 text-sm text-slate-400">Access your analytics workspace and continue where you left off.</p>
        <div className="mt-4 space-y-3">
          <input className="w-full rounded-xl border border-white/15 bg-white/5 p-3 text-slate-100 placeholder:text-slate-500" value={email} onChange={(e: ChangeEvent<HTMLInputElement>) => setEmail(e.target.value)} placeholder="Email" />
          <input className="w-full rounded-xl border border-white/15 bg-white/5 p-3 text-slate-100 placeholder:text-slate-500" value={password} onChange={(e: ChangeEvent<HTMLInputElement>) => setPassword(e.target.value)} placeholder="Password" type="password" />
          {error ? <p className="text-sm text-red-600">{error}</p> : null}
          <button className="btn-primary w-full">Login</button>
          <p className="text-center text-sm text-slate-400">
            New here? <Link href="/signup" className="text-cyan-300">Create an account</Link>
          </p>
        </div>
      </form>
    </main>
  );
}
