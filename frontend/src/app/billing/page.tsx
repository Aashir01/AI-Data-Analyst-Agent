"use client";

import { useState } from "react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/ui/app-shell";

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
    <AppShell title="Billing" subtitle="Choose a plan that matches your analytics velocity.">
      <div className="grid gap-4 md:grid-cols-2">
        <div className="glass-panel p-5">
          <h2 className="font-display text-xl font-semibold text-slate-100">Free</h2>
          <p className="mt-2 text-slate-400">For initial exploration and evaluation.</p>
          <ul className="mt-4 list-disc pl-5 text-sm text-slate-300">
            <li>5 datasets / month</li>
            <li>200 chat queries</li>
            <li>Basic insights</li>
          </ul>
        </div>
        <div className="glass-panel border-cyan-400/40 p-5">
          <h2 className="font-display text-xl font-semibold text-slate-100">Pro</h2>
          <p className="mt-2 text-slate-400">For teams making daily data-driven decisions.</p>
          <ul className="mt-4 list-disc pl-5 text-sm text-slate-300">
            <li>1000 datasets / month</li>
            <li>20,000 chat queries</li>
            <li>Advanced forecasting and exports</li>
          </ul>
          <button onClick={upgrade} disabled={loading} className="btn-primary mt-4">Upgrade to Pro</button>
        </div>
      </div>
    </AppShell>
  );
}
