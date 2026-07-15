const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const res = await fetch(`${API_URL}${endpoint}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

export const api = {
  query: (query: string, context = {}) =>
    apiRequest("/query", {
      method: "POST",
      body: JSON.stringify({ query, context }),
    }),

  runPipeline: (params = {}) =>
    apiRequest("/pipeline/run", {
      method: "POST",
      body: JSON.stringify({ source: "demo", limit: 200, ...params }),
    }),

  getAgents: () => apiRequest<any>("/agents"),

  getAgentCard: (name: string) => apiRequest<any>(`/agents/${name}/card`),

  getWorkflow: (id: string) => apiRequest<any>(`/workflow/${id}`),

  chat: (messages: Array<{ role: string; content: string }>) =>
    apiRequest("/chat", {
      method: "POST",
      body: JSON.stringify({ messages }),
    }),

  health: () => apiRequest("/health"),
};
