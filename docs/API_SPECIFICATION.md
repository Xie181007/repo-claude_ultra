# Kontrak API Konseptual

**Status:** Draft untuk review; bukan kontrak implementasi final.

## Prinsip

- API versioned (`/api/v1`) dan menggunakan schema terstruktur.
- REST untuk command/query; WebSocket untuk event progres.
- Semua endpoint memerlukan autentikasi kecuali health check lokal yang secara eksplisit dibatasi.
- Otorisasi dicek di Core untuk setiap task, perangkat, tool, approval, dan operasi.
- Setiap mutasi memiliki request ID/idempotency key sesuai semantik operasi dan menghasilkan audit event.

## Endpoint awal

| Method | Path | Tujuan |
|---|---|---|
| POST | `/api/v1/tasks` | Membuat task dari instruksi pengguna. |
| GET | `/api/v1/tasks` | Membaca daftar task berizin. |
| GET | `/api/v1/tasks/{task_id}` | Membaca status, plan, dan ringkasan task. |
| POST | `/api/v1/tasks/{task_id}/plan` | Meminta pembuatan/perbarui plan. |
| POST | `/api/v1/tasks/{task_id}/plan/generate` | Menghasilkan plan dengan model lokal yang dikonfigurasi. |
| POST | `/api/v1/tasks/{task_id}/approvals` | Menyetujui atau menolak aksi yang ditampilkan. |
| POST | `/api/v1/tasks/{task_id}/cancel` | Meminta pembatalan task. |
| GET | `/api/v1/tools` | Membaca tool terdaftar dan status konfigurasi workspace. |
| GET | `/api/v1/tasks/{task_id}/tools/workspace.list_files` | Melihat file biasa di root workspace. |
| POST | `/api/v1/tasks/{task_id}/tools/workspace.read_file` | Membaca file teks UTF-8 di root workspace. |
| POST | `/api/v1/tasks/{task_id}/tools/workspace.create_file` | Mengusulkan pembuatan file baru dan menunggu approval. |
| POST | `/api/v1/tasks/{task_id}/actions/{action_id}/decision` | Menolak atau menyetujui aksi spesifik; approval menjalankan aksi tersebut. |
| POST | `/api/v1/emergency-stop` | Memblokir dispatch dan menghentikan pekerjaan aktif. |
| GET | `/api/v1/devices` | Membaca perangkat yang telah dipasangkan. |
| GET | `/api/v1/tools` | Membaca tool dan deklarasi permission. |
| GET | `/api/v1/audit` | Membaca audit sesuai otorisasi. |
| WS | `/api/v1/events` | Menerima event task/device yang boleh diakses. |

WebSocket masih rancangan dan belum tersedia. Endpoint REST diimplementasikan pada fondasi Core awal. `plan/generate` memerlukan Ollama lokal aktif dan `AGENT_CORE_LOCAL_MODEL` terisi; permintaan dibatasi ke loopback.

Tool workspace hanya aktif jika `AGENT_CORE_WORKSPACE` menunjuk direktori yang tersedia. Tool hanya mengakses file langsung di root itu. Baca dibatasi 1 MB dan UTF-8. `create_file` hanya membuat file baru sampai 1 MB, tidak pernah menimpa file, dan memerlukan approval atas root workspace, nama, serta isi yang persis. Keputusan dilakukan melalui action-specific endpoint; approval rencana umum tidak mengotorisasi tool.

## Bentuk data konseptual

`Task`: `id`, `instruction`, `status`, `plan[]`, `created_at`, `updated_at`, `device_id?`, `error?`, `summary?`.

`PlanStep`: `id`, `description`, `tool_id?`, `target?`, `input_schema?`, `risk`, `approval_required`, `status`. Implementasi awal menerima daftar deskripsi string; schema langkah lengkap belum tersedia.

`Approval`: `id`, `task_id`, `step_id`, `decision`, `approved_action_digest`, `expires_at`, `actor_id`, `created_at`.

`ToolDescriptor`: `id`, `version`, `description`, `input_schema`, `output_schema`, `permissions[]`, `risk_class`, `execution_limits`, `device_types[]`.

`TaskEvent`: `event_id`, `task_id`, `sequence`, `type`, `timestamp`, `payload`.

Schema final, error codes, pagination, retention, dan event compatibility masih harus dirancang. Approval awal hanya meninjau plan; belum memberikan otorisasi eksekusi tool.

## Error categories

Gunakan error terstruktur untuk `unauthorized`, `forbidden`, `not_found`, `invalid_state`, `approval_required`, `conflict`, `rate_limited`, `provider_unavailable`, `tool_failed`, `cancelled`, dan `internal_error`. Jangan mengembalikan secret atau detail internal yang membuka akses.

## Invariants

- Task hanya bergerak melalui transisi status yang diizinkan.
- Approval tidak berlaku untuk aksi dengan parameter berbeda atau setelah kedaluwarsa.
- Emergency Stop menang sebelum dispatch tool baru.
- Event memiliki urutan per task dan klien dapat mendeteksi celah/rekoneksi.
- Keputusan dan eksekusi sensitif menghasilkan audit event.
