export type TaskStatus =
  | "Pending"
  | "Planning"
  | "Awaiting Approval"
  | "Running"
  | "Completed"
  | "Failed"
  | "Cancelled";

export type Task = {
  id: string;
  instruction: string;
  status: TaskStatus;
  plan: string[];
  summary: string | null;
  created_at: string;
  updated_at: string;
};

export type ToolAction = {
  action_id: string;
  tool_id: string;
  status: string;
  proposal: {
    workspace_root?: string;
    filename?: string;
    content?: string;
  };
  result: { filename?: string; size_bytes?: number } | null;
  created_at: string;
};

export type AuditEvent = {
  id: string;
  task_id: string | null;
  event_type: string;
  actor: string;
  payload: Record<string, unknown>;
  created_at: string;
};

export type WorkspaceFile = { filename: string; size_bytes: number };
export type ToolDescriptor = {
  id: string;
  description: string;
  approval_required: boolean;
  enabled: boolean;
};

export type SystemStatus = { emergency_stop: boolean; updated_at: string };
