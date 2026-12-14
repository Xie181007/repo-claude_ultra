import { fetch as tauriFetch } from "@tauri-apps/plugin-http";
import type {
  AuditEvent,
  SystemStatus,
  Task,
  ToolAction,
  ToolDescriptor,
  WorkspaceFile,
} from "./types";

const API = "http://127.0.0.1:8765";

async function request<T>(path: string, token?: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  const response = await tauriFetch(`${API}${path}`, { ...init, headers });
  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const body = (await response.json()) as { detail?: string };
      detail = body.detail ?? detail;
    } catch {
      // Keep the HTTP status when the server does not return JSON.
    }
    throw new Error(detail);
  }
  return (await response.json()) as T;
}

export const api = {
  health: () => request<{ status: string }>("/health"),
  tasks: (token: string) => request<Task[]>("/api/v1/tasks", token),
  task: (token: string, id: string) => request<Task>(`/api/v1/tasks/${id}`, token),
  createTask: (token: string, instruction: string) =>
    request<Task>("/api/v1/tasks", token, {
      method: "POST",
      body: JSON.stringify({ instruction }),
    }),
  generatePlan: (token: string, id: string) =>
    request<Task>(`/api/v1/tasks/${id}/plan/generate`, token, { method: "POST" }),
  decidePlan: (token: string, id: string, decision: "approve" | "reject") =>
    request<Task>(`/api/v1/tasks/${id}/approvals`, token, {
      method: "POST",
      body: JSON.stringify({ decision }),
    }),
  actions: (token: string, id: string) =>
    request<ToolAction[]>(`/api/v1/tasks/${id}/actions`, token),
  decideAction: (token: string, taskId: string, actionId: string, decision: "approve" | "reject") =>
    request<{ action_id: string; status: string; result?: unknown }>(
      `/api/v1/tasks/${taskId}/actions/${actionId}/decision`,
      token,
      { method: "POST", body: JSON.stringify({ decision }) },
    ),
  tools: (token: string) => request<ToolDescriptor[]>("/api/v1/tools", token),
  files: (token: string, taskId: string) =>
    request<{ files: WorkspaceFile[]; truncated: boolean }>(
      `/api/v1/tasks/${taskId}/tools/workspace.list_files`,
      token,
    ),
  readFile: (token: string, taskId: string, filename: string) =>
    request<{ filename: string; size_bytes: number; content: string }>(
      `/api/v1/tasks/${taskId}/tools/workspace.read_file`,
      token,
      { method: "POST", body: JSON.stringify({ filename }) },
    ),
  createFile: (token: string, taskId: string, filename: string, content: string) =>
    request<ToolAction>(`/api/v1/tasks/${taskId}/tools/workspace.create_file`, token, {
      method: "POST",
      body: JSON.stringify({ filename, content }),
    }),
  system: (token: string) => request<SystemStatus>("/api/v1/system", token),
  emergencyStop: (token: string, active: boolean) =>
    request<SystemStatus>("/api/v1/emergency-stop", token, {
      method: "POST",
      body: JSON.stringify({ active }),
    }),
  audit: (token: string) => request<AuditEvent[]>("/api/v1/audit?limit=100", token),
};
