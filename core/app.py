"""HTTP API and local persistence for the first AI Core milestone."""

from __future__ import annotations

import json
import os
import secrets
import sqlite3
import hashlib
import threading
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field

from core.model_router import ModelError, configured_planner
from core.tools import ToolError, WorkspaceTools

TaskStatus = Literal[
    "Pending",
    "Planning",
    "Awaiting Approval",
    "Running",
    "Completed",
    "Failed",
    "Cancelled",
]
TERMINAL_STATUSES = {"Completed", "Failed", "Cancelled"}
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "Pending": {"Planning", "Cancelled"},
    "Planning": {"Awaiting Approval", "Running", "Failed", "Cancelled"},
    "Awaiting Approval": {"Planning", "Cancelled"},
    "Running": {"Awaiting Approval", "Completed", "Failed", "Cancelled"},
    "Completed": set(),
    "Failed": set(),
    "Cancelled": set(),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_transition(current: str, target: str) -> None:
    if current == target:
        return
    if target not in ALLOWED_TRANSITIONS.get(current, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Task cannot transition from {current} to {target}",
        )


def default_database_path() -> Path:
    state_root = os.environ.get("XDG_STATE_HOME")
    base = Path(state_root) if state_root else Path.home() / ".local" / "state"
    return base / "autonomous-agent-core" / "core.sqlite3"


class TaskCreate(BaseModel):
    instruction: str = Field(min_length=1, max_length=20_000)
    device_id: str | None = Field(default=None, max_length=200)


class PlanUpdate(BaseModel):
    steps: list[str] = Field(min_length=1, max_length=100)
    requires_approval: bool = True


class ApprovalDecision(BaseModel):
    decision: Literal["approve", "reject"]
    note: str | None = Field(default=None, max_length=2_000)


class EmergencyStopUpdate(BaseModel):
    active: bool
    reason: str | None = Field(default=None, max_length=2_000)


class FileReadRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=120)


class FileCreateRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=120)
    content: str = Field(max_length=1_000_000)


class ActionDecision(BaseModel):
    decision: Literal["approve", "reject"]


class Store:
    def __init__(self, path: Path):
        self.path = path
        self.dispatch_lock = threading.RLock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self.connect() as db:
            db.executescript(
                """
                PRAGMA journal_mode = WAL;
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    instruction TEXT NOT NULL,
                    status TEXT NOT NULL,
                    plan_json TEXT NOT NULL DEFAULT '[]',
                    summary TEXT,
                    device_id TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_events (
                    id TEXT PRIMARY KEY,
                    task_id TEXT,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(task_id) REFERENCES tasks(id)
                );
                CREATE INDEX IF NOT EXISTS audit_events_task_idx
                    ON audit_events(task_id, created_at);
                CREATE TABLE IF NOT EXISTS system_state (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                INSERT OR IGNORE INTO system_state(key, value, updated_at)
                    VALUES ('emergency_stop', 'false', CURRENT_TIMESTAMP);
                CREATE TABLE IF NOT EXISTS tool_actions (
                    id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    tool_id TEXT NOT NULL,
                    input_json TEXT NOT NULL,
                    input_digest TEXT NOT NULL,
                    approved_digest TEXT,
                    status TEXT NOT NULL,
                    result_json TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(task_id) REFERENCES tasks(id)
                );
                """
            )
            task_columns = {
                row["name"] for row in db.execute("PRAGMA table_info(tasks)").fetchall()
            }
            if "summary" not in task_columns:
                db.execute("ALTER TABLE tasks ADD COLUMN summary TEXT")

    def record_event(
        self,
        db: sqlite3.Connection,
        event_type: str,
        actor: str,
        payload: dict[str, Any],
        task_id: str | None = None,
    ) -> None:
        db.execute(
            "INSERT INTO audit_events VALUES (?, ?, ?, ?, ?, ?)",
            (str(uuid4()), task_id, event_type, actor, json.dumps(payload), utc_now()),
        )

    @staticmethod
    def action_digest(payload_json: str) -> str:
        return hashlib.sha256(payload_json.encode("utf-8")).hexdigest()

    @staticmethod
    def task_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "instruction": row["instruction"],
            "status": row["status"],
            "plan": json.loads(row["plan_json"]),
            "summary": row["summary"],
            "device_id": row["device_id"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }


def create_app(database_path: Path | None = None, token: str | None = None) -> FastAPI:
    auth_token = token or os.environ.get("AGENT_CORE_TOKEN")
    if not auth_token:
        raise RuntimeError(
            "Set AGENT_CORE_TOKEN or start the service with `python -m core` "
            "to create a temporary local token."
        )

    store = Store(database_path or default_database_path())

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield

    app = FastAPI(
        title="Autonomous AI Agent Core",
        version="0.1.0",
        description="Local task API with approval, audit, and bounded workspace file tools.",
        lifespan=lifespan,
    )
    app.state.store = store
    app.state.auth_token = auth_token

    async def require_token(
        request: Request,
        authorization: str | None = Header(default=None),
    ) -> str:
        expected = f"Bearer {request.app.state.auth_token}"
        if not authorization or not secrets.compare_digest(authorization, expected):
            raise HTTPException(status_code=401, detail="Bearer token required")
        return "local-user"

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "local-core"}

    @app.post("/api/v1/tasks", status_code=201)
    def create_task(body: TaskCreate, actor: str = Depends(require_token)) -> dict[str, Any]:
        now = utc_now()
        task_id = str(uuid4())
        with store.dispatch_lock:
            with store.connect() as db:
                stopped = db.execute(
                    "SELECT value FROM system_state WHERE key = 'emergency_stop'"
                ).fetchone()["value"] == "true"
                if stopped:
                    raise HTTPException(status_code=423, detail="Emergency Stop is active")
                db.execute(
                    "INSERT INTO tasks(id, instruction, status, device_id, created_at, updated_at) "
                    "VALUES (?, ?, 'Pending', ?, ?, ?)",
                    (task_id, body.instruction, body.device_id, now, now),
                )
                store.record_event(
                    db,
                    "task.created",
                    actor,
                    {"device_id": body.device_id, "instruction_length": len(body.instruction)},
                    task_id,
                )
                row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return store.task_dict(row)

    @app.get("/api/v1/tasks")
    def list_tasks(
        actor: str = Depends(require_token),
        limit: int = Query(default=50, ge=1, le=200),
    ) -> list[dict[str, Any]]:
        del actor
        with store.connect() as db:
            rows = db.execute(
                "SELECT * FROM tasks ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [store.task_dict(row) for row in rows]

    @app.get("/api/v1/tasks/{task_id}")
    def get_task(task_id: str, actor: str = Depends(require_token)) -> dict[str, Any]:
        del actor
        with store.connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return store.task_dict(row)

    @app.post("/api/v1/tasks/{task_id}/plan")
    def attach_plan(
        task_id: str, body: PlanUpdate, actor: str = Depends(require_token)
    ) -> dict[str, Any]:
        status: TaskStatus = "Planning"
        now = utc_now()
        with store.connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="Task not found")
            ensure_transition(row["status"], status)
            if body.requires_approval:
                ensure_transition(status, "Awaiting Approval")
                status = "Awaiting Approval"
            db.execute(
                "UPDATE tasks SET status = ?, plan_json = ?, summary = NULL, updated_at = ? WHERE id = ?",
                (status, json.dumps(body.steps), now, task_id),
            )
            store.record_event(
                db,
                "task.plan_attached",
                actor,
                {"step_count": len(body.steps), "requires_approval": body.requires_approval},
                task_id,
            )
            updated = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return store.task_dict(updated)

    @app.post("/api/v1/tasks/{task_id}/plan/generate")
    def generate_plan(task_id: str, actor: str = Depends(require_token)) -> dict[str, Any]:
        with store.connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="Task not found")
            ensure_transition(row["status"], "Planning")
            instruction = row["instruction"]
            db.execute(
                "UPDATE tasks SET status = 'Planning', updated_at = ? WHERE id = ?",
                (utc_now(), task_id),
            )
            store.record_event(db, "task.planning_started", actor, {}, task_id)

        try:
            planner = configured_planner()
            plan = planner.create_plan(instruction)
        except ModelError as exc:
            with store.connect() as db:
                store.record_event(
                    db,
                    "task.planning_failed",
                    actor,
                    {"reason": str(exc)},
                    task_id,
                )
            raise HTTPException(status_code=503, detail=str(exc)) from exc

        with store.connect() as db:
            current = db.execute("SELECT status FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if current is None or current["status"] != "Planning":
                raise HTTPException(status_code=409, detail="Task state changed while planning")
            next_status: TaskStatus = "Awaiting Approval"
            ensure_transition(current["status"], next_status)
            db.execute(
                "UPDATE tasks SET status = ?, plan_json = ?, summary = ?, updated_at = ? WHERE id = ?",
                (next_status, json.dumps(plan.steps), plan.summary, utc_now(), task_id),
            )
            store.record_event(
                db,
                "task.plan_generated",
                actor,
                {"provider": planner.name, "model": getattr(planner, "model", "unknown"), "step_count": len(plan.steps)},
                task_id,
            )
            updated = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return store.task_dict(updated)

    @app.post("/api/v1/tasks/{task_id}/approvals")
    def decide_approval(
        task_id: str, body: ApprovalDecision, actor: str = Depends(require_token)
    ) -> dict[str, Any]:
        now = utc_now()
        with store.connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="Task not found")
            if row["status"] != "Awaiting Approval":
                raise HTTPException(status_code=409, detail="Task is not awaiting approval")
            pending_action = db.execute(
                "SELECT 1 FROM tool_actions WHERE task_id = ? AND status = 'Awaiting Approval' LIMIT 1",
                (task_id,),
            ).fetchone()
            if pending_action:
                raise HTTPException(
                    status_code=409,
                    detail="Use the action-specific decision endpoint for a pending tool action",
                )
            next_status: TaskStatus = "Planning" if body.decision == "approve" else "Cancelled"
            ensure_transition(row["status"], next_status)
            db.execute(
                "UPDATE tasks SET status = ?, updated_at = ? WHERE id = ?",
                (next_status, now, task_id),
            )
            event_type = (
                "task.plan_approved" if body.decision == "approve" else "task.plan_rejected"
            )
            store.record_event(
                db,
                event_type,
                actor,
                {"note": body.note},
                task_id,
            )
            updated = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return store.task_dict(updated)

    @app.post("/api/v1/tasks/{task_id}/cancel")
    def cancel_task(task_id: str, actor: str = Depends(require_token)) -> dict[str, Any]:
        now = utc_now()
        with store.dispatch_lock:
            with store.connect() as db:
                row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
                if row is None:
                    raise HTTPException(status_code=404, detail="Task not found")
                if row["status"] in TERMINAL_STATUSES:
                    raise HTTPException(status_code=409, detail="Task is already terminal")
                ensure_transition(row["status"], "Cancelled")
                db.execute(
                    "UPDATE tasks SET status = 'Cancelled', updated_at = ? WHERE id = ?",
                    (now, task_id),
                )
                db.execute(
                    "UPDATE tool_actions SET status = 'Cancelled', input_json = '{}', updated_at = ? "
                    "WHERE task_id = ? AND status = 'Awaiting Approval'",
                    (now, task_id),
                )
                store.record_event(db, "task.cancelled", actor, {}, task_id)
                updated = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return store.task_dict(updated)

    @app.post("/api/v1/emergency-stop")
    def set_emergency_stop(
        body: EmergencyStopUpdate, actor: str = Depends(require_token)
    ) -> dict[str, Any]:
        now = utc_now()
        with store.dispatch_lock:
            with store.connect() as db:
                db.execute(
                    "UPDATE system_state SET value = ?, updated_at = ? WHERE key = 'emergency_stop'",
                    (str(body.active).lower(), now),
                )
                rows = []
                if body.active:
                    rows = db.execute(
                        "SELECT id FROM tasks WHERE status IN ('Pending', 'Planning', 'Awaiting Approval', 'Running')"
                    ).fetchall()
                    db.execute(
                        "UPDATE tasks SET status = 'Cancelled', updated_at = ? "
                        "WHERE status IN ('Pending', 'Planning', 'Awaiting Approval', 'Running')",
                        (now,),
                    )
                    db.execute(
                        "UPDATE tool_actions SET status = 'Cancelled', input_json = '{}', updated_at = ? "
                        "WHERE status = 'Awaiting Approval'",
                        (now,),
                    )
                    for row in rows:
                        store.record_event(
                            db, "task.cancelled_by_emergency_stop", actor, {}, row["id"]
                        )
                store.record_event(
                    db,
                    "system.emergency_stop_activated" if body.active else "system.emergency_stop_cleared",
                    actor,
                    {"reason": body.reason, "cancelled_task_count": len(rows)},
                )
        return {"active": body.active, "updated_at": now}

    @app.get("/api/v1/tools")
    def list_tools(actor: str = Depends(require_token)) -> list[dict[str, Any]]:
        del actor
        workspace_enabled = bool(os.environ.get("AGENT_CORE_WORKSPACE", "").strip())
        return [
            {
                "id": "workspace.list_files",
                "description": "List regular files in the configured workspace root.",
                "permission": "AGENT_CORE_WORKSPACE",
                "approval_required": False,
                "enabled": workspace_enabled,
            },
            {
                "id": "workspace.read_file",
                "description": "Read a UTF-8 file from the configured workspace root.",
                "permission": "AGENT_CORE_WORKSPACE",
                "approval_required": False,
                "enabled": workspace_enabled,
            },
            {
                "id": "workspace.create_file",
                "description": "Create a new UTF-8 file in the configured workspace root.",
                "permission": "AGENT_CORE_WORKSPACE",
                "approval_required": True,
                "enabled": workspace_enabled,
            },
        ]

    @app.get("/api/v1/tasks/{task_id}/tools/workspace.list_files")
    def workspace_list_files(
        task_id: str, actor: str = Depends(require_token)
    ) -> dict[str, Any]:
        with store.dispatch_lock:
            with store.connect() as db:
                stopped = db.execute(
                    "SELECT value FROM system_state WHERE key = 'emergency_stop'"
                ).fetchone()["value"] == "true"
                if stopped:
                    raise HTTPException(status_code=423, detail="Emergency Stop is active")
                task = db.execute("SELECT status FROM tasks WHERE id = ?", (task_id,)).fetchone()
                if task is None:
                    raise HTTPException(status_code=404, detail="Task not found")
                if task["status"] not in {"Planning", "Running"}:
                    raise HTTPException(status_code=409, detail="Task is not ready to use tools")
                try:
                    files = WorkspaceTools.from_environment().list_files()
                except ToolError as exc:
                    raise HTTPException(status_code=503, detail=str(exc)) from exc
                store.record_event(
                    db,
                    "tool.executed",
                    actor,
                    {"tool_id": "workspace.list_files", "result_count": len(files)},
                    task_id,
                )
        return {"files": files, "truncated": len(files) >= WorkspaceTools.MAX_LIST_ITEMS}

    @app.post("/api/v1/tasks/{task_id}/tools/workspace.read_file")
    def workspace_read_file(
        task_id: str, body: FileReadRequest, actor: str = Depends(require_token)
    ) -> dict[str, Any]:
        with store.dispatch_lock:
            with store.connect() as db:
                stopped = db.execute(
                    "SELECT value FROM system_state WHERE key = 'emergency_stop'"
                ).fetchone()["value"] == "true"
                if stopped:
                    raise HTTPException(status_code=423, detail="Emergency Stop is active")
                task = db.execute("SELECT status FROM tasks WHERE id = ?", (task_id,)).fetchone()
                if task is None:
                    raise HTTPException(status_code=404, detail="Task not found")
                if task["status"] not in {"Planning", "Running"}:
                    raise HTTPException(status_code=409, detail="Task is not ready to use tools")
                try:
                    result = WorkspaceTools.from_environment().read_file(body.filename)
                except ToolError as exc:
                    raise HTTPException(status_code=400, detail=str(exc)) from exc
                store.record_event(
                    db,
                    "tool.executed",
                    actor,
                    {
                        "tool_id": "workspace.read_file",
                        "filename": result["filename"],
                        "size_bytes": result["size_bytes"],
                    },
                    task_id,
                )
        return result

    @app.post("/api/v1/tasks/{task_id}/tools/workspace.create_file", status_code=202)
    def propose_file_creation(
        task_id: str, body: FileCreateRequest, actor: str = Depends(require_token)
    ) -> dict[str, Any]:
        try:
            workspace = WorkspaceTools.from_environment()
            filename = workspace._filename(body.filename)
            if len(body.content.encode("utf-8")) > WorkspaceTools.MAX_CREATE_BYTES:
                raise ToolError("File content exceeds the 1 MB create limit")
        except ToolError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        action_input = {
            "workspace_root": str(workspace.root),
            "filename": filename,
            "content": body.content,
        }
        canonical_input = json.dumps(action_input, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        digest = store.action_digest(canonical_input)
        action_id = str(uuid4())
        now = utc_now()
        with store.dispatch_lock:
            with store.connect() as db:
                stopped = db.execute(
                    "SELECT value FROM system_state WHERE key = 'emergency_stop'"
                ).fetchone()["value"] == "true"
                if stopped:
                    raise HTTPException(status_code=423, detail="Emergency Stop is active")
                task = db.execute("SELECT status FROM tasks WHERE id = ?", (task_id,)).fetchone()
                if task is None:
                    raise HTTPException(status_code=404, detail="Task not found")
                if task["status"] not in {"Planning", "Running"}:
                    raise HTTPException(status_code=409, detail="Task is not ready to propose a tool action")
                ensure_transition(task["status"], "Awaiting Approval")
                db.execute(
                    "INSERT INTO tool_actions(id, task_id, tool_id, input_json, input_digest, status, created_at, updated_at) "
                    "VALUES (?, ?, 'workspace.create_file', ?, ?, 'Awaiting Approval', ?, ?)",
                    (action_id, task_id, canonical_input, digest, now, now),
                )
                db.execute(
                    "UPDATE tasks SET status = 'Awaiting Approval', updated_at = ? WHERE id = ?",
                    (now, task_id),
                )
                store.record_event(
                    db,
                    "tool.approval_requested",
                    actor,
                    {
                        "action_id": action_id,
                        "tool_id": "workspace.create_file",
                        "filename": filename,
                        "size_bytes": len(body.content.encode("utf-8")),
                        "input_digest": digest,
                    },
                    task_id,
                )
        return {
            "action_id": action_id,
            "task_id": task_id,
            "tool_id": "workspace.create_file",
            "status": "Awaiting Approval",
            "workspace_root": str(workspace.root),
            "filename": filename,
            "content": body.content,
            "approval_required": True,
        }

    @app.post("/api/v1/tasks/{task_id}/actions/{action_id}/decision")
    def decide_tool_action(
        task_id: str,
        action_id: str,
        body: ActionDecision,
        actor: str = Depends(require_token),
    ) -> dict[str, Any]:
        now = utc_now()
        with store.dispatch_lock:
            with store.connect() as db:
                stopped = db.execute(
                    "SELECT value FROM system_state WHERE key = 'emergency_stop'"
                ).fetchone()["value"] == "true"
                if stopped:
                    raise HTTPException(status_code=423, detail="Emergency Stop is active")
                action = db.execute(
                    "SELECT * FROM tool_actions WHERE id = ? AND task_id = ?",
                    (action_id, task_id),
                ).fetchone()
                if action is None:
                    raise HTTPException(status_code=404, detail="Action not found")
                if action["status"] != "Awaiting Approval":
                    raise HTTPException(status_code=409, detail="Action is no longer awaiting approval")
                task = db.execute("SELECT status FROM tasks WHERE id = ?", (task_id,)).fetchone()
                if task is None or task["status"] != "Awaiting Approval":
                    raise HTTPException(status_code=409, detail="Task is not awaiting approval")

                if body.decision == "reject":
                    db.execute(
                        "UPDATE tool_actions SET status = 'Rejected', input_json = '{}', updated_at = ? WHERE id = ?",
                        (now, action_id),
                    )
                    db.execute(
                        "UPDATE tasks SET status = 'Planning', updated_at = ? WHERE id = ?",
                        (now, task_id),
                    )
                    store.record_event(
                        db,
                        "tool.action_rejected",
                        actor,
                        {"action_id": action_id, "tool_id": action["tool_id"]},
                        task_id,
                    )
                    return {"action_id": action_id, "status": "Rejected"}

                current_digest = store.action_digest(action["input_json"])
                if not secrets.compare_digest(current_digest, action["input_digest"]):
                    raise HTTPException(status_code=409, detail="Action changed after it was proposed")
                approved_digest = current_digest
                if not secrets.compare_digest(approved_digest, action["input_digest"]):
                    raise HTTPException(status_code=409, detail="Approval does not match the proposed action")
                payload = json.loads(action["input_json"])
                failure: str | None = None
                try:
                    if action["tool_id"] != "workspace.create_file":
                        raise ToolError("Unknown tool action")
                    workspace = WorkspaceTools.from_environment()
                    if str(workspace.root) != payload["workspace_root"]:
                        raise ToolError("Configured workspace changed after approval was requested")
                    result = workspace.create_file(payload["filename"], payload["content"])
                except ToolError as exc:
                    db.execute(
                        "UPDATE tool_actions SET status = 'Failed', input_json = '{}', approved_digest = ?, updated_at = ? WHERE id = ?",
                        (current_digest, now, action_id),
                    )
                    db.execute(
                        "UPDATE tasks SET status = 'Planning', updated_at = ? WHERE id = ?",
                        (now, task_id),
                    )
                    store.record_event(
                        db,
                        "tool.execution_failed",
                        actor,
                        {"action_id": action_id, "tool_id": action["tool_id"], "reason": str(exc)},
                        task_id,
                    )
                    failure = str(exc)
                    result = None

                if failure is None:
                    db.execute(
                        "UPDATE tool_actions SET status = 'Completed', input_json = '{}', approved_digest = ?, result_json = ?, updated_at = ? WHERE id = ?",
                        (approved_digest, json.dumps(result), now, action_id),
                    )
                    db.execute(
                        "UPDATE tasks SET status = 'Planning', updated_at = ? WHERE id = ?",
                        (now, task_id),
                    )
                    store.record_event(
                        db,
                        "tool.executed",
                        actor,
                        {
                            "action_id": action_id,
                            "tool_id": action["tool_id"],
                            "filename": result["filename"],
                            "size_bytes": result["size_bytes"],
                            "approved_digest": approved_digest,
                        },
                        task_id,
                    )
                    return {"action_id": action_id, "status": "Completed", "result": result}
            if failure is not None:
                raise HTTPException(status_code=409, detail=failure)

    @app.get("/api/v1/tasks/{task_id}/actions")
    def list_task_actions(
        task_id: str, actor: str = Depends(require_token)
    ) -> list[dict[str, Any]]:
        del actor
        with store.connect() as db:
            task = db.execute("SELECT 1 FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if task is None:
                raise HTTPException(status_code=404, detail="Task not found")
            rows = db.execute(
                "SELECT * FROM tool_actions WHERE task_id = ? ORDER BY created_at",
                (task_id,),
            ).fetchall()
        return [
            {
                "action_id": row["id"],
                "tool_id": row["tool_id"],
                "status": row["status"],
                "proposal": json.loads(row["input_json"]),
                "result": json.loads(row["result_json"]) if row["result_json"] else None,
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }
            for row in rows
        ]

    @app.get("/api/v1/audit")
    def get_audit(
        actor: str = Depends(require_token),
        task_id: str | None = None,
        limit: int = Query(default=100, ge=1, le=500),
    ) -> list[dict[str, Any]]:
        del actor
        with store.connect() as db:
            if task_id:
                rows = db.execute(
                    "SELECT * FROM audit_events WHERE task_id = ? ORDER BY created_at DESC LIMIT ?",
                    (task_id, limit),
                ).fetchall()
            else:
                rows = db.execute(
                    "SELECT * FROM audit_events ORDER BY created_at DESC LIMIT ?", (limit,)
                ).fetchall()
        return [
            {
                "id": row["id"],
                "task_id": row["task_id"],
                "event_type": row["event_type"],
                "actor": row["actor"],
                "payload": json.loads(row["payload_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    @app.get("/api/v1/system")
    def system_status(actor: str = Depends(require_token)) -> dict[str, Any]:
        del actor
        with store.connect() as db:
            stopped = db.execute(
                "SELECT value, updated_at FROM system_state WHERE key = 'emergency_stop'"
            ).fetchone()
        return {"emergency_stop": stopped["value"] == "true", "updated_at": stopped["updated_at"]}

    return app
