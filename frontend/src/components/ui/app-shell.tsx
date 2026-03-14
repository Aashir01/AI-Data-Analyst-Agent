import Link from "next/link";
import { ReactNode } from "react";

const navItems = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/billing", label: "Billing" },
  { href: "/settings", label: "Settings" },
  { href: "/admin", label: "Admin" },
];

export function AppShell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <main className="min-h-screen px-5 py-6 md:px-10">
      <div className="mx-auto max-w-7xl">
        <header className="glass-panel mb-6 flex flex-col gap-4 p-4 md:flex-row md:items-center md:justify-between md:p-5">
          <div>
            <p className="text-xs uppercase tracking-[0.22em] text-cyan-300">DataSense AI</p>
            <h1 className="font-display text-2xl font-semibold text-slate-50 md:text-3xl">{title}</h1>
            <p className="text-sm text-slate-300">{subtitle}</p>
          </div>
          <nav className="flex flex-wrap gap-2">
            {navItems.map((item) => (
              <Link key={item.href} href={item.href} className="nav-chip">
                {item.label}
              </Link>
            ))}
          </nav>
        </header>
        {children}
      </div>
    </main>
  );
}
