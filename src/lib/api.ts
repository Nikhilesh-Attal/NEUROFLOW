import type { ExtractionResult, HealthState, Project, Requirement } from "@/lib/types";
const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try { response = await fetch(`${API_BASE}${path}`, { ...init, headers: { "Content-Type": "application/json", ...(init?.headers || {}) }, cache: "no-store" }); }
  catch { throw new Error(`Cannot reach NEUROFLOW backend at ${API_BASE}. Start FastAPI and check NEXT_PUBLIC_API_URL.`); }
  const body = await response.json().catch(() => null);
  if (!response.ok) throw new Error(typeof body?.detail === "string" ? body.detail : `Request failed (${response.status}).`);
  return body as T;
}
export const api = {
  baseUrl: API_BASE,
  health: () => request<HealthState>("/health"),
  databaseHealth: () => request<HealthState>("/health/db"),
  aiHealth: () => request<HealthState>("/health/ai"),
  listProjects: () => request<Project[]>("/api/v1/projects"),
  createProject: (payload: { name: string; description: string; target_stack: Record<string, string> }) => request<Project>("/api/v1/projects", { method: "POST", body: JSON.stringify(payload) }),
  extractRequirements: (id: string, description: string) => request<ExtractionResult>(`/api/v1/projects/${id}/requirements/extract`, { method: "POST", body: JSON.stringify({ description }) }),
  listRequirements: (id: string) => request<Requirement[]>(`/api/v1/projects/${id}/requirements`),
  approveRequirements: (id: string) => request<{ project_id: string; status: string; approved_count: number }>(`/api/v1/projects/${id}/requirements/approve`, { method: "POST" }),
};
