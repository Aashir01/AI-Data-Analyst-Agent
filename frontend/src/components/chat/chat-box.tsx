"use client";

import { ChangeEvent, useState } from "react";
import { apiFetch } from "@/lib/api";

type Message = { role: "user" | "assistant"; content: string };

export function ChatBox({ datasetId }: { datasetId: string }) {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const ensureSession = async (): Promise<string> => {
    if (sessionId) return sessionId;
    const created = await apiFetch<{ session_id: string }>(`/datasets/${datasetId}/chat/sessions`, {
      method: "POST",
      body: JSON.stringify({ title: "Dataset Chat" }),
    });
    setSessionId(created.session_id);
    return created.session_id;
  };

  const send = async () => {
    if (!input.trim()) return;
    setLoading(true);
    try {
      const sid = await ensureSession();
      const prompt = input;
      setMessages((prev: Message[]) => [...prev, { role: "user", content: prompt }]);
      setInput("");

      const result = await apiFetch<{ answer: string }>(
        `/datasets/${datasetId}/chat/sessions/${sid}/messages`,
        {
          method: "POST",
          body: JSON.stringify({ content: prompt }),
        }
      );
      setMessages((prev: Message[]) => [...prev, { role: "assistant", content: result.answer }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card p-4">
      <h3 className="font-display text-lg font-semibold">Chat With Data</h3>
      <div className="mt-3 h-72 space-y-2 overflow-y-auto rounded-xl border border-slate-200 p-3">
        {messages.map((m: Message, i: number) => (
          <div key={i} className={m.role === "user" ? "text-right" : "text-left"}>
            <span className="inline-block rounded-xl bg-slate-100 px-3 py-2 text-sm">{m.content}</span>
          </div>
        ))}
      </div>
      <div className="mt-3 flex gap-2">
        <input
          className="w-full rounded-xl border border-slate-300 px-3 py-2"
          value={input}
          onChange={(e: ChangeEvent<HTMLInputElement>) => setInput(e.target.value)}
          placeholder="Ask about revenue, trends, anomalies..."
        />
        <button disabled={loading} onClick={send} className="btn-primary disabled:opacity-60">
          Ask
        </button>
      </div>
    </div>
  );
}
