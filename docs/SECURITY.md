# Rancangan Keamanan

**Status:** Prinsip dan kontrol awal; perlu threat model rinci sebelum tool execution lintas perangkat.

## Sasaran keamanan

Pengguna mengendalikan setiap tindakan yang dapat menimbulkan dampak. Least privilege, persetujuan yang bermakna, isolasi eksekusi, privasi, dan bukti audit berlaku di Core dan agent. Output model dianggap input tidak tepercaya.

## Aset dan batas kepercayaan

- Aset: file lokal, pesan dan data aplikasi, kredensial provider, memori, task, approval, serta identitas perangkat.
- Batas: user ↔ UI; UI ↔ Core; Core ↔ model provider; Core ↔ device agent; tool sandbox ↔ host OS.
- Ancaman awal: prompt injection, model/tool hallucination, credential leakage, perangkat tidak sah, replay event/perintah, tool dengan cakupan berlebih, proses macet, dan log yang menyimpan data sensitif.

## Kontrol minimum

1. **Default deny:** tool harus terdaftar, punya schema, scope, permission, dan kebijakan dampak sebelum dapat dipanggil.
2. **Approval:** persetujuan terikat pada tool, target, parameter, dan masa berlaku. Perubahan parameter membatalkan approval. Penghapusan, pengiriman, instalasi, perubahan pengaturan, dan perintah sistem memerlukan approval yang sesuai.
3. **Enforcement di Core:** jangan mengandalkan UI atau instruksi model untuk memutuskan akses.
4. **Sandbox:** batasi path, executable, environment, jaringan, durasi, ukuran input/output, dan resource. Hindari menjalankan shell umum sebagai tool serbaguna.
5. **Secrets:** gunakan penyimpanan OS bila tersedia; redaksi output dan log; jangan masukkan secret ke prompt kecuali diperlukan dan disetujui.
6. **Privacy:** klasifikasikan data sebelum model routing; tunjukkan tujuan/provider untuk data yang dikirim; sediakan penghapusan memory dan riwayat sesuai kebijakan.
7. **Device identity:** autentikasi dan otorisasi per perangkat; batasi pairing, rotasi/revokasi token, cegah replay, dan lindungi transport jaringan.
8. **Audit:** catat actor, task, device, tool/version, keputusan izin/approval, waktu, hasil, dan error. Simpan metadata minimum; jangan log secret.
9. **Emergency Stop:** blokir dispatch baru seketika, batalkan task yang dapat dihentikan, dan catat hasil pembatalan. UI menunjukkan tindakan yang tidak bisa dihentikan seketika.
10. **Recovery:** retry hanya untuk operasi yang aman/idempotent atau setelah evaluasi; jangan mengulang tindakan eksternal tanpa memastikan hasil sebelumnya.

## Tool workspace MVP

`AGENT_CORE_WORKSPACE` adalah batas akses tool desktop pertama. Tool hanya melihat file reguler di direktori root, tidak mengikuti symlink, tidak menerima path bertingkat, membatasi data baca/tulis hingga 1 MB, dan hanya membaca UTF-8. Pembuatan file baru selalu menampilkan nama dan isi untuk approval, mengikat approval ke digest payload, menggunakan mode file privat, serta menolak jika nama sudah ada. Tidak tersedia overwrite, delete, recursive access, atau shell.

Daftar/baca merupakan akses baca yang diaktifkan secara eksplisit dengan konfigurasi workspace. Pembuatan file memerlukan approval per aksi yang mencakup root workspace, nama, dan isi; bila workspace berubah sebelum approval, eksekusi ditolak. Konten proposal disimpan lokal selama menunggu keputusan, lalu dihapus dari payload action setelah action selesai, ditolak, dibatalkan, atau gagal. Emergency Stop dan pembatalan task diserialisasi dengan dispatch dalam satu proses Core.

## Aturan approval yang diusulkan

Approval dapat diberikan per tindakan, atau untuk rencana terbatas yang menjelaskan tool, target, dan parameter. Approval luas atau permanen tidak diasumsikan. Pengguna dapat menolak, mencabut izin, atau menghentikan task. Ketika dampak tidak diketahui, sistem berhenti dan meminta keputusan.

## Batasan dan pekerjaan lanjutan

Dokumen ini bukan security audit atau jaminan implementasi aman. Sebelum tool execution dirilis, buat threat model per tool/OS, tentukan sandbox konkret, credential lifecycle, pairing flow, retensi log/data, dan perilaku Emergency Stop untuk subprocess. Tidak ada mekanisme yang boleh melewati pembatasan OS atau izin pengguna.
