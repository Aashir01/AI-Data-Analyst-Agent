import Link from "next/link";

export default function HomePage() {
  return (
    <main className="min-h-screen px-5 py-8 md:px-10 md:py-12">
      <section className="hero-gradient mx-auto max-w-7xl rounded-3xl border border-white/15 p-6 shadow-2xl md:p-10">
        <div className="grid gap-8 lg:grid-cols-[1.2fr,0.8fr]">
          <div>
            <p className="mb-4 text-xs font-semibold uppercase tracking-[0.24em] text-cyan-300">DataSense AI Agent</p>
            <h1 className="font-display text-4xl font-bold leading-tight text-slate-100 md:text-6xl">
              Build Decisions Like A High-Performance Data Team
            </h1>
            <p className="mt-5 max-w-2xl text-lg text-slate-300">
              Upload data, trigger autonomous analysis, detect anomalies, forecast trends, and chat with your business metrics through a modern AI analyst workspace.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link href="/signup" className="btn-primary">Start Free</Link>
              <Link href="/login" className="btn-secondary">Sign In</Link>
              <Link href="/dashboard" className="btn-secondary">Open Workspace</Link>
            </div>
          </div>
          <div className="glass-panel p-5 md:p-6">
            <h2 className="font-display text-xl font-semibold text-slate-100">Agent Capabilities</h2>
            <div className="mt-4 grid gap-3 text-sm text-slate-300">
              <div className="rounded-xl border border-white/10 bg-white/5 p-3">Dataset profiling and quality scoring</div>
              <div className="rounded-xl border border-white/10 bg-white/5 p-3">Anomaly and correlation intelligence</div>
              <div className="rounded-xl border border-white/10 bg-white/5 p-3">Narrative insights with recommendations</div>
              <div className="rounded-xl border border-white/10 bg-white/5 p-3">Forecast-ready trend diagnostics</div>
              <div className="rounded-xl border border-white/10 bg-white/5 p-3">Chat with safe data execution controls</div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
