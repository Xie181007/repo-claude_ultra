# Changelog

Semua perubahan penting dicatat di sini. Belum ada rilis produk.

## Unreleased

- Menambahkan PRD, panduan agen, roadmap, rancangan arsitektur/API/keamanan, dan panduan pengembangan awal.
- Mengganti README placeholder dengan ringkasan status dan peta dokumentasi.
- Mencatat keputusan produk bahwa AI Core berjalan lokal di laptop dan produk diarahkan untuk mengendalikan laptop serta ponsel Android terhubung melalui izin OS.
- Menambahkan fondasi Core Python/FastAPI dengan SQLite, endpoint task/plan/approval/cancel, audit log, token sementara, dan Emergency Stop.
- Menambahkan planner terstruktur melalui adapter Ollama lokal yang hanya dapat menghubungi host loopback.
- Menambahkan tool workspace untuk daftar/baca dan pembuatan file baru dengan approval yang terikat pada workspace dan payload.
- Belum ada UI desktop atau aplikasi Android.
- Pemeriksaan sintaks Python dan `git diff --check` berhasil; belum ada test suite atau verifikasi runtime. Ollama/model juga belum dipasang.
