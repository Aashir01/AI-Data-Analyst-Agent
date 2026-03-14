import Link from "next/link";

export default function HomePage() {
  return (
    <main className="min-h-screen px-6 py-10 md:px-16">
      <section className="mx-auto max-w-6xl rounded-3xl border border-slate-200 bg-white/90 p-10 shadow-lg">
        <div className="grid gap-8 md:grid-cols-2">
          <div>
            <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-emerald-700">DataSense AI</p>
            <h1 className="font-display text-4xl font-bold leading-tight text-ink md:text-5xl">
              Your Autonomous AI Data Analyst for Revenue, Growth, and Risk Insights
            </h1>
            <p className="mt-5 text-lg text-slate-600">
              Upload CSV or Excel datasets, run profiling and anomaly detection, generate dashboards, and chat with your data in plain English.
            </p>
            <div className="mt-8 flex gap-3">
              <Link href="/signup" className="btn-primary">Start Free</Link>
              <Link href="/dashboard" className="btn-secondary">View Dashboard</Link>
            </div>
          </div>
          <div className="card p-6">
            <h2 className="font-display text-xl font-semibold">What You Get</h2>
            <ul className="mt-4 space-y-3 text-slate-700">
              <li>Automated profiling, correlation and anomaly detection</li>
              <li>AI-generated business insights and recommendations</li>
              <li>Trend forecasting and interactive charting</li>
              <li>Multi-tenant SaaS controls with billing and admin analytics</li>
            </ul>
          </div>
        </div>
      </section>
    </main>
  );
}
