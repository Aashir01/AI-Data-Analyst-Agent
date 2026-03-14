import { ReactNode } from "react";

export function MetricCard({ label, value, hint, icon }: { label: string; value: string | number; hint: string; icon?: ReactNode }) {
  return (
    <div className="glass-panel p-4">
      <div className="mb-2 flex items-center justify-between">
        <p className="text-xs uppercase tracking-[0.18em] text-slate-400">{label}</p>
        {icon}
      </div>
      <p className="font-display text-3xl font-semibold text-slate-100">{value}</p>
      <p className="mt-2 text-sm text-slate-400">{hint}</p>
    </div>
  );
}
