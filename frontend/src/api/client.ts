import type {
  AiStatus,
  Complaint,
  ComplaintFields,
  CopilotResponse,
  Vocabulary,
} from "../types";

// In dev, Vite proxies /api → FastAPI. In prod, set VITE_API_URL.
const BASE = import.meta.env.VITE_API_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  getVocabulary: () => request<Vocabulary>("/api/vocabulary"),
  getAiStatus: () => request<AiStatus>("/api/ai/status"),

  listComplaints: () => request<Complaint[]>("/api/complaints"),
  createComplaint: (payload: Record<string, unknown>) =>
    request<Complaint>("/api/complaints", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  copilot: (message: string, fields: ComplaintFields, history: unknown[]) =>
    request<CopilotResponse>("/api/ai/copilot", {
      method: "POST",
      body: JSON.stringify({ message, fields, history }),
    }),

  copilotFile: async (file: File, fields: ComplaintFields): Promise<CopilotResponse> => {
    const form = new FormData();
    form.append("file", file);
    form.append("fields", JSON.stringify(fields));
    const res = await fetch(`${BASE}/api/ai/copilot-file`, {
      method: "POST",
      body: form,
    });
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = (await res.json()).detail ?? detail;
      } catch {
        /* ignore */
      }
      throw new Error(detail);
    }
    return res.json();
  },
};
