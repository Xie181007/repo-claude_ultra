# Panduan Agen Pengembangan

## Sumber kebenaran

- [PRD.md](PRD.md) adalah spesifikasi produk utama.
- [ROADMAP.md](ROADMAP.md) adalah urutan milestone yang disetujui.
- Dokumen dalam `docs/` menjelaskan rancangan dan kontrak yang belum tentu sudah diimplementasikan.

## Sebelum mengubah kode

1. Baca PRD dan dokumen area yang akan diubah.
2. Periksa repository dan working tree; jangan menganggap fitur sudah tersedia.
3. Tulis rencana teknis kecil beserta risiko, batas izin, dan cara verifikasi sebelum implementasi.
4. Jika ada keputusan arsitektur besar atau requirement ambigu, dokumentasikan dan minta tinjauan sebelum menjadikannya asumsi implementasi.

## Aturan kerja

- Kerjakan satu milestone kecil pada satu waktu.
- Utamakan least privilege, approval, sandboxing, audit, dan kontrol pengguna.
- Jangan mengakali izin sistem operasi atau menjalankan tool di luar otorisasi.
- Jangan menambahkan dependency tanpa kebutuhan yang jelas.
- Jangan menimpa pekerjaan yang ada sebelum memeriksanya.
- Jangan mengubah file di luar direktori proyek.
- Perbarui dokumentasi, roadmap, dan changelog ketika status atau perilaku produk berubah.
- Jalankan verifikasi yang relevan setelah perubahan implementasi; laporkan perintah dan hasil aktual. Jangan mengklaim test lulus jika belum dijalankan.

## Status dokumen

Repository berada pada tahap implementasi bertahap. AI Core lokal menyediakan task API, planner Ollama, dan tool workspace terbatas; UI desktop, agent Android, dan kontrol perangkat belum tersedia. Dokumen arsitektur/API membedakan fitur yang sudah dikodekan dari yang masih berupa rancangan. Setiap milestone tetap perlu diverifikasi sebelum dinyatakan selesai.
