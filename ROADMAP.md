# Roadmap Pengembangan

**Status:** Usulan awal berdasarkan keputusan produk pada [PRD §15](PRD.md#15-keputusan-produk-dan-hal-yang-masih-terbuka).

## Milestone 0 — Perencanaan dan keputusan MVP

- [x] Inventaris repository awal.
- [x] Catat arsitektur, risiko keamanan, dan kandidat teknologi.
- [x] Buat dokumen produk dan rancangan awal.
- [x] Tetapkan Core berjalan lokal di laptop dan sasaran kendali laptop + Android.
- [x] Tetapkan planner lokal pertama melalui adapter Ollama; model spesifik mengikuti kemampuan laptop dan dipasang pengguna.
- [x] Tetapkan Android companion awal untuk koneksi, instruksi, serta status; tindakan perangkat menyusul berdasarkan prioritas dan izin.
- [x] Batasi tool desktop awal ke daftar/baca file dan buat file baru dalam satu workspace; tanpa overwrite/delete/shell.
- [ ] Pilih model spesifik perangkat, prioritas fitur ponsel berikutnya, dan kebijakan provider cloud.
- [ ] Tinjau kontrak API dan model otorisasi.

**Exit:** scope awal terdokumentasi; implementasi Core awal berjalan sebagai pekerjaan Milestone 1.

## Milestone 1 — Foundation Core Lokal

- [x] Struktur package dan konfigurasi pengembangan awal.
- [x] Model task/status dan persistence SQLite lokal.
- [x] API untuk membuat dan membaca task serta menyertakan rencana.
- [x] Jalankan Core dan penyimpanan secara lokal pada laptop; cloud model tidak menjadi dependensi Core.
- [x] Audit event dasar dan bearer token sementara untuk sesi lokal.
- [x] Emergency Stop memblokir task baru dan membatalkan task aktif di state store.
- [ ] Validasi transisi/status, hardening permission, dan verifikasi terotomasi sebelum milestone ditutup.

**Status:** Implementasi awal tersedia; milestone belum ditutup sampai verifikasi dan hardening dilakukan.

## Milestone 2 — Planner dan model adapter

- [x] Antarmuka planner provider-neutral dengan adapter lokal pertama.
- [x] Planner menghasilkan rencana terstruktur untuk ditinjau; planner tidak memanggil tool.
- [x] Adapter pertama memakai Ollama lokal dan membatasi endpoint ke loopback.
- [ ] Tambahkan konfigurasi/pilihan provider cloud secara opt-in setelah kebijakan privasi dan credential storage disepakati.
- [x] Provider awal dibatasi ke model lokal; instruksi tidak dikirim ke cloud.
- [x] Timeout/provider errors menghasilkan error terstruktur dan audit event.
- [ ] Fallback antar-provider setelah opt-in dan kebijakan privasi disepakati.

**Status:** Planner lokal awal tersedia di kode; milestone belum ditutup sampai verifikasi runtime dan pemilihan local model pada perangkat dilakukan. Model belum dapat mengeksekusi tool.

## Milestone 3 — Tool registry dan approval

- [x] Registrasi awal tool workspace dengan batas input/ukuran dan deklarasi approval.
- [x] Enforcement konfigurasi workspace dan status Emergency Stop di Core.
- [x] Approval membuat file terikat pada digest nama + isi proposal.
- [x] Eksekusi awal hanya daftar/baca dan membuat file baru; tanpa overwrite, delete, atau shell.
- [ ] Tambahkan hasil audit/runtime verification dan tinjau isolasi operasional sebelum milestone ditutup.

**Status:** Tool workspace awal tersedia; belum diverifikasi runtime.

## Milestone 4 — Desktop Agent MVP

- Dashboard React/TypeScript dalam Tauri.
- Chat/task plan, approval, activity monitor, history, dan Emergency Stop.
- Tool desktop pertama dipilih setelah batas MVP disepakati.
- Terminal tetap nonaktif kecuali scope dan approval-nya disetujui.

**Exit:** satu workflow desktop sederhana selesai dengan kontrol dan audit end-to-end.

## Milestone 5 — Android Agent MVP

- Aplikasi Kotlin/Compose untuk koneksi lokal yang aman ke Core laptop, instruksi, status, dan approval.
- Onboarding koneksi dan izin yang jelas.
- Integrasi dan eksekusi tindakan Android sesuai prioritas fitur yang disepakati; gunakan API izin resmi dan approval yang sesuai.

**Exit:** perangkat Android dapat berkomunikasi dengan Core lokal, menampilkan status, dan menjalankan tindakan perangkat yang secara eksplisit disepakati serta diizinkan.

## Milestone 6 — Integrasi dan kesiapan rilis awal

- Sinkronisasi status antarperangkat sesuai threat model.
- Verifikasi recovery, koneksi terputus, permission denial, dan audit.
- Panduan instalasi, konfigurasi model, privasi, dan batasan.

**Exit:** kriteria MVP PRD terpenuhi dan hasil dapat direproduksi.

## Di luar MVP

Multi-agent orchestration, plugin ecosystem publik, shared memory lintas perangkat, tindakan Android luas, dan otonomi tingkat lanjut ditunda sampai fondasi izin dan audit tervalidasi.

## Aturan perubahan roadmap

Setiap milestone implementasi mencatat acceptance criteria, risiko, test/verifikasi, serta perubahan status di changelog. Status “selesai” hanya diberikan setelah bukti verifikasi tersedia.
