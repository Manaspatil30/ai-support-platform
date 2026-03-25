import {
  AnalyticsOverview,
  AuthResponse,
  Conversation,
  DocumentRecord,
  Ticket,
} from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(await response.text());
  }

  return response.json() as Promise<T>;
}

export const api = {
  register: (body: Record<string, unknown>) =>
    request<AuthResponse>("/auth/register", { method: "POST", body: JSON.stringify(body) }),
  login: (body: Record<string, unknown>) =>
    request<AuthResponse>("/auth/login", { method: "POST", body: JSON.stringify(body) }),
  documents: (token: string) =>
    request<{ items: DocumentRecord[] }>("/documents", { headers: { Authorization: `Bearer ${token}` } }),
  conversations: (token: string) =>
    request<{ items: Conversation[] }>("/conversations", {
      headers: { Authorization: `Bearer ${token}` },
    }),
  tickets: (token: string) =>
    request<{ items: Ticket[] }>("/tickets", { headers: { Authorization: `Bearer ${token}` } }),
  analytics: (token: string) =>
    request<AnalyticsOverview>("/analytics/overview", {
      headers: { Authorization: `Bearer ${token}` },
    }),
  chat: (token: string, body: Record<string, unknown>) =>
    request("/chat/query", {
      method: "POST",
      body: JSON.stringify(body),
      headers: { Authorization: `Bearer ${token}` },
    }),
};

export { API_BASE };
