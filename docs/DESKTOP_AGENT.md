# Rancangan Desktop Agent

**Status:** Arah produk dipilih: dashboard dan AI Core berjalan di laptop Linux, dengan kemampuan mengendalikan desktop dan perangkat Android terpasang. Belum ada aplikasi desktop.

## Sasaran MVP

Dashboard React + TypeScript dengan runtime Tauri untuk chat, plan, approval, status task, koneksi perangkat, model/tool settings, execution history, dan Emergency Stop. AI Core berjalan lokal di laptop; model cloud bersifat opsional. Target awal Linux desktop.

## Batas tool

Core melakukan authorization sebelum dispatch. Agent hanya mengekspos tool yang terdaftar dengan schema, scope file/proses, batas waktu/resource, dan hasil terstruktur. Operasi file dan terminal adalah dua permukaan risiko berbeda. Batas akses file, path traversal, symlink, proses anak, jaringan, dan perilaku cancellation harus didefinisikan sebelum tool pertama dirilis.

Terminal umum bukan default aman. Jika masuk MVP, gunakan approval spesifik terhadap command/working directory/environment, tampilkan command sebelum jalan, dan batasi sesi. Jangan mengubah teks model menjadi command shell tanpa validasi dan approval.

Tool pertama yang direncanakan untuk laptop dibatasi pada daftar file, membaca UTF-8, dan membuat file baru di satu root workspace yang dipilih melalui `AGENT_CORE_WORKSPACE`. Baca/list hanya menyentuh item langsung di root; pembuatan file selalu memerlukan approval atas nama dan isi persis. Overwrite, delete, subdirectory traversal, dan terminal tidak tersedia.

## Tauri dan UI

Tauri memberi jembatan dari frontend ke kemampuan native. Expose command allowlist sempit; jangan memberi frontend akses generik ke filesystem atau shell. UI harus menjelaskan tindakan, target, status approval, sumber model, dan hasil. Semua alur harus dapat digunakan dengan keyboard dan tetap menunjukkan status jika Core tidak tersedia.
