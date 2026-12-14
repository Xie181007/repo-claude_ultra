# Rancangan Arsitektur

**Status:** Proposal awal; Core lokal di laptop dan kendali lintas perangkat telah dipilih. Detail pairing dan batas kemampuan masih terbuka.

## Penilaian repository

Repository awal hanya memiliki README placeholder. Tidak ditemukan source code, konfigurasi build, test, atau dokumentasi teknis saat penilaian. Karena itu tidak ada stack berjalan untuk dipertahankan dan seluruh komponen berikut adalah usulan, bukan implementasi.

## Bentuk sistem yang diusulkan

```text
Android Agent ─────┐                 ┌─ Desktop UI (React/TypeScript, Tauri)
                   ├─ Authenticated local API ─ AI Core lokal di laptop (Python/FastAPI)
                   │                    ├─ Task orchestrator/state machine
                   │                    ├─ Planner + model router/adapters
                   │                    ├─ Permission + approval service
                   │                    ├─ Tool registry/dispatcher
                   │                    ├─ Audit + local persistence (SQLite)
                   │                    └─ Device/agent connection manager
                   └───────────────────┴─ Device agents execute bounded, OS-authorized tools
```

Core owns task state, authorization decisions, approval records, and audit. Device agents expose capabilities; they do not receive unrestricted model output as commands. Core validates a proposed tool call against registered schema, user/device permission, approval policy, and task state before dispatch.

## Batas komponen

- **API layer:** autentikasi, schema validation, rate/size limits, REST commands and queries, WebSocket event delivery.
- **Orchestrator:** state machine, cancellation, task ownership, dispatch, retry policy.
- **Planner/model adapter:** convert user request into structured plan; provider-independent interface; no direct authority to execute.
- **Policy/approval:** evaluate tool declarations and task context; persist approval tied to exact action parameters or a bounded plan.
- **Tool registry/agent:** expose versioned schemas and constrained execution; return structured result and error.
- **Persistence/audit:** SQLite for local MVP state and audit; one Core process owns database writes.
- **Clients:** dashboard and mobile companion show proposed action, status, and approval controls; clients are not policy enforcement points.

## Task state flow

```text
Pending → Planning → (Awaiting Approval → Running) → Completed
                         └───────────────→ Cancelled
Running → Failed | Cancelled | (Awaiting Approval for a new sensitive action)
```

Transitions must be explicit, persisted, and audited. Emergency Stop prevents new dispatches and requests cancellation of running work. A tool that cannot be interrupted must report that limitation and be prevented from starting when its risk policy disallows it.

## Komunikasi dan deployment

AI Core dan state utama berjalan lokal pada laptop pengguna. Desktop UI terhubung lokal ke Core. Android berpasangan dan terhubung ke Core laptop melalui jaringan lokal atau mekanisme koneksi aman yang kelak dipilih. REST cocok untuk command/query; WebSocket untuk event. Koneksi lintas perangkat memerlukan identitas perangkat terautentikasi, otorisasi per operasi, perlindungan replay, dan transport terlindungi. Pairing, token issuance, penemuan host, dan pemulihan koneksi masih perlu dirancang.

Core lokal tidak berarti model cloud wajib. Adapter cloud dapat digunakan hanya bila pengguna memilih/mengaktifkannya dan kebijakan privasi mengizinkan; planner, tool policy, persistence, dan audit tetap dimiliki Core lokal.

## Kesesuaian teknologi

- Kotlin/Compose is a reasonable native Android choice; Android platform permissions remain authoritative.
- React/TypeScript inside Tauri is a reasonable Linux desktop dashboard. Tauri bridges web UI to native capabilities, so command exposure must be allowlisted and narrow.
- Python/FastAPI fits a modular Core and supports REST/WebSocket communication.
- SQLite fits a local, low-write-concurrency MVP. Do not share its file directly among devices/processes; route access through Core. Consider a client/server database only if deployment/concurrency needs require it.
- Local model choice is deferred until hardware, latency, licensing, and data-classification targets are known.

## Keputusan arsitektur terbuka

1. Required local inference scope for first MVP.
2. Desktop tool boundary, including whether terminal is in MVP.
3. First Android capabilities (for example notifications, calendar, messaging, files, or voice).
4. Identity/pairing model, local network discovery, and recovery for multiple devices.

## Sumber teknis

- [Tauri architecture](https://v2.tauri.app/concept/architecture/)
- [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/)
- [SQLite appropriate uses](https://sqlite.org/whentouse.html)
- [Android Compose-first guidance](https://developer.android.com/develop/ui/compose/first?hl=en)
