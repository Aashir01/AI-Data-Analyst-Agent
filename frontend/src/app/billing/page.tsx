"use client";

import { useState } from "react";
import { apiFetch } from "@/lib/api";

export default function BillingPage() {
  const [loading, setLoading] = useState(false);

  const upgrade = async () => {
    setLoading(true);
    try {
      const res = await apiFetch<{ checkout_url: string }>("/billing/checkout-session", {
        method: "POST",
        body: JSON.stringify({
          plan: "pro",
          success_url: window.location.origin + "/billing?success=1",
          cancel_url: window.location.origin + "/billing?canceled=1",
        }),
      });
      window.location.href = res.checkout_url;
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="mx-auto max-w-3xl px-6 py-10">
      <h1 className="font-display text-3xl font-semibold">Billing</h1>
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        <div className="card p-5">
          <h2 className="font-display text-xl font-semibold">Free</h2>
          <p className="mt-2 text-slate-600">For initial exploration and evaluation.</p>
          <ul className="mt-4 list-disc pl-5 text-sm text-slate-700">
            <li>5 datasets / month</li>
            <li>200 chat queries</li>
            <li>Basic insights</li>
          </ul>
        </div>
        <div className="card p-5">
          <h2 className="font-display text-xl font-semibold">Pro</h2>
          <p className="mt-2 text-slate-600">For teams making daily data-driven decisions.</p>
          <ul className="mt-4 list-disc pl-5 text-sm text-slate-700">
            <li>1000 datasets / month</li>
            <li>20,000 chat queries</li>
            <li>Advanced forecasting and exports</li>
          </ul>
          <button onClick={upgrade} disabled={loading} className="btn-primary mt-4">Upgrade to Pro</button>
        </div>
      </div>
    </main>
  );
}
