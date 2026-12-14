# Rancangan AI Core

**Status:** Fondasi task/API/audit lokal, planner Ollama, dan tool workspace terbatas telah diimplementasikan. Memory belum tersedia; model runtime dan tool belum diverifikasi.

## Tanggung jawab

Core menerima instruksi, membuat task, meminta plan kepada planner, memilih model/provider sesuai kebijakan, mengelola approval, memvalidasi tool call, dispatch ke agent, memonitor hasil, dan menulis audit.

Implementasi awal menyediakan penyimpanan task SQLite, REST API lokal, persetujuan atas plan, audit event, Emergency Stop, serta daftar/baca/buat-file terbatas di workspace. Endpoint pembuatan plan memakai adapter provider-neutral dengan implementasi Ollama loopback. Persetujuan plan dan persetujuan aksi tool terpisah; hanya endpoint aksi spesifik yang dapat membuat file setelah approval.

Untuk menggunakan planner, pasang Ollama dan model yang sesuai pada laptop, lalu set `AGENT_CORE_LOCAL_MODEL` ke nama model lokal yang tersedia sebelum menjalankan Core. Model tidak diunduh otomatis dan tidak ada data yang dikirim ke layanan cloud oleh adapter ini. API Ollama `/api/chat` mendukung output JSON terstruktur dengan schema, yang digunakan untuk memvalidasi plan sebelum disimpan ([Ollama structured outputs](https://github.com/ollama/ollama/blob/main/docs/capabilities/structured-outputs.mdx)).

## Pipeline task

1. Autentikasi actor dan validasi input.
2. Buat task `Pending`, catat event penerimaan.
3. Pindah ke `Planning`; planner menghasilkan plan terstruktur dan asumsi.
4. Tampilkan plan untuk ditinjau; tandai langkah yang memerlukan approval.
5. Setelah approval, evaluasi ulang izin dan kondisi task sebelum dispatch.
6. Jalankan langkah yang diizinkan; stream status dan hasil.
7. Berhenti, minta approval baru, atau gagal ketika scope berubah/izin tidak tersedia.
8. Simpan ringkasan hanya menurut preferensi memory/retensi.

## Adapter model dan router

Adapter menyamakan antarmuka untuk provider cloud dan runtime lokal: capability, context limit, data handling, timeout, structured output, dan error mapping. Router memakai kebijakan eksplisit yang dapat diperiksa: pilihan pengguna, privasi/klasifikasi, ketersediaan, kemampuan perangkat, biaya, dan fallback. Routing tidak memberi model otoritas tool.

Local inference merupakan pilihan, bukan default universal. Model tertentu baru dipilih setelah pengukuran perangkat, lisensi, kualitas, dan biaya pemeliharaan.

## Planner

Planner menghasilkan langkah, dependensi, tool yang diusulkan, input schema, risiko, kebutuhan approval, dan kriteria selesai. Planner tidak memanggil tool secara langsung. Core memvalidasi plan, menolak tool tak dikenal, dan meminta klarifikasi jika target atau dampak ambigu.

## Memory

Pisahkan konteks task sementara dari preferensi/memory jangka panjang. Memory jangka panjang opt-in, memiliki sumber dan waktu, dapat dilihat, diedit, dan dihapus pengguna. Jangan menyimpan secret atau mengubah memory berdasarkan output model tanpa persetujuan.

## Recovery dan observability

Timeout, error provider, tool failure, dan disconnect menjadi event terstruktur. Retry hanya bila aman dan idempotent; tindakan eksternal tidak diulang otomatis jika hasil sebelumnya tidak diketahui. Catat latency, status, model id, dan kategori error tanpa memasukkan data sensitif yang tidak perlu.
