const runtimeDefaultApiBase =
  typeof window !== "undefined" && window.location.hostname === "127.0.0.1"
    ? "http://127.0.0.1:8000/api/v1"
    : "http://localhost:8000/api/v1";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || runtimeDefaultApiBase;

export function getAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("datasense_token");
}

export function setAuthToken(token: string): void {
  if (typeof window === "undefined") return;
  localStorage.setItem("datasense_token", token);
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getAuthToken();
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);

  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
      cache: "no-store",
    });
  } catch {
    throw new Error(
      "Network error: backend is unreachable or blocked by CORS. Ensure backend runs on http://127.0.0.1:8000 and CORS allows your frontend origin."
    );
  }

  if (!response.ok) {
    let message = `Request failed with ${response.status}`;
    try {
      const json = await response.json();
      if (json?.detail) message = String(json.detail);
      else if (json?.message) message = String(json.message);
    } catch {
      const body = await response.text();
      if (body) message = body;
    }
    throw new Error(message);
  }

  return (await response.json()) as T;
}
