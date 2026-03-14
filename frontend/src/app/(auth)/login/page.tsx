"use client";

import { ChangeEvent, FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch, setAuthToken } from "@/lib/api";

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
      <form onSubmit={submit} className="card w-full p-6">
        <h1 className="font-display text-2xl font-semibold">Login</h1>
        <div className="mt-4 space-y-3">
          <input className="w-full rounded-xl border border-slate-300 p-2" value={email} onChange={(e: ChangeEvent<HTMLInputElement>) => setEmail(e.target.value)} placeholder="Email" />
          <input className="w-full rounded-xl border border-slate-300 p-2" value={password} onChange={(e: ChangeEvent<HTMLInputElement>) => setPassword(e.target.value)} placeholder="Password" type="password" />
          {error ? <p className="text-sm text-red-600">{error}</p> : null}
          <button className="btn-primary w-full">Login</button>
        </div>
      </form>
    </main>
  );
}
