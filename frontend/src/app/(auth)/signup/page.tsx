"use client";

import { ChangeEvent, FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch, setAuthToken } from "@/lib/api";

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
      <form onSubmit={submit} className="card w-full p-6">
        <h1 className="font-display text-2xl font-semibold">Create account</h1>
        <div className="mt-4 space-y-3">
          <input className="w-full rounded-xl border border-slate-300 p-2" placeholder="Full name" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, full_name: e.target.value }))} />
          <input className="w-full rounded-xl border border-slate-300 p-2" placeholder="Organization" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, tenant_name: e.target.value }))} />
          <input className="w-full rounded-xl border border-slate-300 p-2" placeholder="Email" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, email: e.target.value }))} />
          <input className="w-full rounded-xl border border-slate-300 p-2" placeholder="Password" type="password" onChange={(e: ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, password: e.target.value }))} />
          {error ? <p className="text-sm text-red-600">{error}</p> : null}
          <button className="btn-primary w-full">Sign Up</button>
        </div>
      </form>
    </main>
  );
}
