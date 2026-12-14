# Panduan Pengembangan

**Status:** Panduan awal untuk repository tahap perencanaan.

## Sebelum implementasi

1. Baca [AGENTS.md](../AGENTS.md), [PRD](../PRD.md), dan dokumen komponen terkait.
2. Periksa keadaan repository dan perubahan lokal.
3. Pilih satu milestone roadmap; tulis acceptance criteria dan risiko sebelum coding.
4. Jangan mengunci keputusan yang masih terbuka di PRD tanpa tinjauan.

## Struktur target

```text
core/       AI Core dan API
android/    Android companion
desktop/    Dashboard dan runtime desktop
shared/     Kontrak/schema bersama jika sesuai implementasi
tests/      Verifikasi lintas komponen
projects/   Prototipe atau contoh terisolasi bila dibutuhkan
docs/       Dokumen produk dan teknis
```

Struktur ini target, belum dibuat sebagai source tree karena belum ada implementasi.

## Milestone dan verifikasi

Pisahkan perubahan menjadi unit kecil. Untuk setiap perubahan implementasi, jalankan pemeriksaan yang relevan dengan komponen yang disentuh, catat perintah dan hasil aktual, dan perbarui dokumentasi. Jangan menambah test atau mengklaim hasil yang tidak dijalankan. Kriteria test per stack (pytest, Android tests, Playwright) baru ditetapkan ketika stack dan CI tersedia.

## Perubahan dokumentasi

Perbarui PRD hanya melalui revisi kebutuhan; ROADMAP untuk status/urutan milestone; CHANGELOG untuk perubahan yang terlihat; dan dokumen komponen untuk kontrak atau perilaku. Bedakan dengan jelas antara proposal, implementasi, dan hasil verifikasi.

## Status saat ini

Fondasi Core awal ada di `core/` dan metadata dependency ada di `pyproject.toml`. Paket dan Ollama/model belum dipasang, API dan tool workspace belum diverifikasi saat runtime, dan belum tersedia CI atau test suite. Belum ada UI desktop atau agent Android.

Untuk menjalankan service di Linux, buat virtual environment, pasang package, lalu mulai Core:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m core
```

Service mengikat ke `127.0.0.1:8765` dan mencetak bearer token sementara untuk sesi tersebut. Jangan bagikan token. Database default tersimpan pada direktori state pengguna Linux (`~/.local/state/autonomous-agent-core/` atau `XDG_STATE_HOME`).

Planner lokal memerlukan Ollama yang sudah berjalan pada loopback dan model yang sudah tersedia di Ollama. Set `AGENT_CORE_LOCAL_MODEL` sesuai nama model. Core tidak mengunduh model dan tidak mengirim instruksi ke cloud. Endpoint planner akan mengembalikan service error jika konfigurasi/model lokal tidak tersedia.

Tool workspace memerlukan direktori yang dipilih pengguna, misalnya `export AGENT_CORE_WORKSPACE="$PWD/workspace"` setelah direktori tersebut dibuat. Core hanya membaca file UTF-8 langsung di root itu dan membuat file baru setelah approval. Konten proposal disimpan lokal selama menunggu keputusan, lalu dihapus dari payload action setelah action disetujui, ditolak, dibatalkan, atau gagal.
