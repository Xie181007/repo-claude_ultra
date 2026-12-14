# Autonomous AI Agent Ecosystem — Master PRD

**Versi:** 1.0  
**Status:** Early Development  
**Tanggal:** Desember 2026

> Satu ekosistem cerdas. Banyak perangkat. Workflow otonom. Eksekusi tetap dikendalikan manusia.

## 1. Visi dan tujuan

Membangun ekosistem AI Autonomous Agent untuk membantu aktivitas sehari-hari, pekerjaan teknis, pengembangan software, otomatisasi, dan pengelolaan perangkat. Sistem memahami instruksi bahasa alami, merencanakan pekerjaan kompleks, menggunakan tools sesuai izin, menjaga konteks yang disetujui, memantau proses, menangani kegagalan secara aman, dan melaporkan hasil yang dapat diverifikasi.

Otonomi selalu dibatasi oleh otorisasi pengguna dan pembatasan sistem operasi. Agen tidak boleh menganggap keputusan model pasti benar atau mencoba melewati kontrol keamanan.

## 2. Platform sasaran

- **Android Agent:** input teks/suara, status workflow, notifikasi dan integrasi perangkat sesuai izin Android.
- **Desktop Agent:** dashboard dan workflow komputer, coding, file, aplikasi, dan terminal sesuai izin.
- **AI Core:** reasoning, planning, memory, model management, tools, orkestrasi, approval, monitoring, dan audit.

Target awal kompatibilitas adalah Android dan Linux desktop.

## 3. Arsitektur produk

Pengguna berinteraksi melalui unified interface. AI Orchestrator mengatur task dan berkoordinasi dengan planner, memory, security/permission manager, model router, dan tool registry. Tool dieksekusi melalui agent pada perangkat yang terhubung. Execution, approval, dan audit menjadi bagian dari alur yang sama.

AI Core harus modular agar provider/model dapat diganti tanpa membangun ulang seluruh aplikasi. Arsitektur teknis rinci berada di [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## 4. Functional requirements

| ID | Modul | Kebutuhan |
|---|---|---|
| FR-01 | Natural Language | Memahami instruksi teks dan suara. |
| FR-02 | Task Planner | Memecah instruksi kompleks menjadi subtugas dan rencana yang dapat ditinjau. |
| FR-03 | Autonomous Execution | Menjalankan tugas melalui tools terdaftar dan diizinkan. |
| FR-04 | Memory | Menyimpan konteks dan preferensi yang disetujui pengguna. |
| FR-05 | Model Manager | Mengatur model cloud dan lokal. |
| FR-06 | Tool Registry | Mengelola tools dan integrasi aplikasi beserta izin dan dampaknya. |
| FR-07 | Cross-device | Menghubungkan Android dan desktop dengan kontrol pengguna. |
| FR-08 | Monitoring | Memantau progres dan status task. |
| FR-09 | Error Recovery | Mendeteksi kegagalan dan mencoba pemulihan yang aman serta tercatat. |
| FR-10 | Audit Log | Mencatat aktivitas agen dan penggunaan tools tanpa membocorkan secret. |

## 5. Sistem AI hybrid

Cloud AI dapat digunakan untuk reasoning kompleks, analisis kode, dan perencanaan yang memerlukan model besar. Local AI dapat menangani tugas sederhana, klasifikasi, ekstraksi, serta operasi offline. Model router mempertimbangkan kompleksitas, jaringan, privasi, biaya, dan kemampuan perangkat.

Provider tidak boleh dikunci. Pengguna dapat memilih model; fallback harus tercatat. Data sensitif diproses lokal jika layak. Local model tidak dipaksakan pada perangkat yang tidak memenuhi kebutuhan performa. Model dan ambang routing spesifik belum dipilih.

## 6. Autonomous workflow

Alur standar: pahami tujuan → hasilkan rencana → identifikasi tools dan dampaknya → minta approval bila diperlukan → eksekusi → monitor → lakukan recovery aman bila tersedia → tampilkan hasil yang dapat diverifikasi → tawarkan ringkasan yang disimpan sesuai preferensi pengguna.

Status task: `Pending`, `Planning`, `Awaiting Approval`, `Running`, `Completed`, `Failed`, `Cancelled`.

## 7. Keamanan

Keamanan adalah komponen inti. Sistem memerlukan permission manager per fitur/aplikasi, human approval untuk tindakan penting, sandbox, audit log, secret management, kontrol privasi, dan Emergency Stop. Penghapusan file, pengiriman pesan, perubahan pengaturan penting, instalasi software, serta perintah sistem harus dilindungi mekanisme approval yang sesuai.

Detail kontrol dan batas ancaman ada di [docs/SECURITY.md](docs/SECURITY.md). Implementasi wajib mematuhi izin OS dan tidak boleh mengakalinya.

## 8. Antarmuka pengguna

Dashboard tunggal mencakup chat, task manager, activity monitor, status koneksi perangkat, pemilih model, memory manager, tool management, permission management, execution history, dan settings. Arah visual: modern, minimalis, futuristik; aksen orange/gold dan warm white pada latar gelap.

## 9. Non-functional requirements

| Kategori | Persyaratan |
|---|---|
| Performance | Ringan dan tidak membebani perangkat. |
| Scalability | Mendukung platform dan agent tambahan. |
| Reliability | Error handling dan recovery aman. |
| Security | Least privilege. |
| Maintainability | Modular dan terdokumentasi. |
| Compatibility | Android dan Linux desktop sebagai target awal. |
| Offline | Fungsi lokal tetap tersedia tanpa internet. |
| Extensibility | Plugin dan tools tambahan. |

## 10. Teknologi yang diusulkan

| Komponen | Kandidat awal | Catatan |
|---|---|---|
| Android | Kotlin, Jetpack Compose | Aplikasi native; izin Android tetap menjadi batas kemampuan. |
| Desktop UI | React + TypeScript | Dashboard. |
| Desktop runtime | Tauri | Perlu API native yang dibatasi untuk eksekusi tool. |
| AI Core | Python + FastAPI | API lokal dan orkestrasi. |
| Komunikasi | REST API, WebSocket | REST untuk perintah/query; WebSocket untuk event/status. |
| Database | SQLite | Penyimpanan lokal dengan satu pemilik proses. |
| Local AI | Gemma family/model kompatibel | Kandidat, belum divalidasi pada perangkat sasaran. |
| Cloud AI | Adapter provider-independent | Hindari ketergantungan pada satu penyedia. |
| Authentication | Token-based | Bentuk provisioning, rotasi, dan trust perangkat belum diputuskan. |
| Testing | Pytest, Android tests, Playwright | Jenis dan cakupan test mengikuti milestone. |

Pemilihan teknologi final harus divalidasi selama desain teknis. Pemrosesan AI berat tidak dijalankan lokal secara default.

## 11. Roadmap

1. Foundation: AI Core, model router, task planner, tool registry, permission system.
2. Desktop Agent: dashboard, chat, task execution, file tools berizin, terminal dengan approval.
3. Android Agent: aplikasi, input teks/suara, izin Android, task management, monitoring perangkat.
4. Cross-device Intelligence: sinkronisasi, shared task/memory yang dikendalikan pengguna, remote monitoring.
5. Advanced Autonomy: multi-agent orchestration, advanced planning, plugins, automated testing, intelligent recovery.

Milestone yang dipersempit untuk MVP dirinci di [ROADMAP.md](ROADMAP.md).

## 12. MVP

AI Core menerima instruksi, membuat task plan, menggunakan tools terdaftar, menyediakan approval, monitoring, audit log, Emergency Stop, serta pilihan model cloud/lokal. Desktop Agent menjalankan tugas sederhana. Android Agent berkomunikasi dengan Core.

MVP dimulai dengan pembuatan rencana memakai model lokal yang dikonfigurasi. MVP awal belum menjalankan tindakan pada perangkat. Android mulai sebagai companion untuk koneksi, input instruksi, dan status task. Detail tool desktop dan model yang cocok untuk perangkat pengguna masih perlu ditetapkan; lihat bagian 15.

## 13. Definition of Done

Fitur selesai jika implementasi sesuai requirement, unit dan integration test yang relevan lulus, tidak ada akses tanpa izin, error handling tersedia, dokumentasi diperbarui, tidak merusak fitur berjalan, dan hasil dapat diverifikasi. Klaim kelulusan harus didukung eksekusi test yang nyata.

## 14. Batasan proyek

Tidak membangun seluruh fitur sekaligus, memberi akses tanpa batas, mewajibkan cloud, mengunci provider, menganggap model selalu benar, atau mengorbankan keamanan demi otonomi.

## 15. Keputusan produk dan hal yang masih terbuka

Keputusan yang telah diberikan pengguna:

- AI Core dan orkestrasi utama berjalan lokal di laptop.
- Produk diarahkan untuk mengendalikan laptop dan ponsel Android yang terhubung, sebagai asisten bergaya Jarvis.
- Kontrol perangkat hanya melalui API dan izin resmi sistem operasi. Persetujuan manusia tetap berlaku untuk tindakan sensitif; sistem tidak boleh melewati pembatasan OS.
- Model cloud tetap opsional sesuai kebijakan hybrid pada §5. Core harus tetap bisa beroperasi lokal; penggunaan cloud memerlukan konfigurasi/pilihan pengguna dan aturan privasi yang sesuai.

Hal yang masih perlu diputuskan:

1. Model lokal apa yang sesuai dengan kemampuan laptop pengguna? Adapter awal memakai server Ollama lokal; model tidak dibundel atau diunduh otomatis.
2. Tool desktop awal dibatasi pada daftar/baca file dan membuat file baru dalam satu workspace yang dikonfigurasi. Overwrite, delete, dan terminal ditunda; ekspansi scope memerlukan tinjauan.
3. Fitur ponsel apa yang diprioritaskan setelah koneksi, input instruksi, dan status (misalnya notifikasi, kalender, pesan, file, suara), dengan memperhatikan izin dan batas Android?
4. Apakah/kapankah provider cloud diaktifkan, setelah consent, pengelolaan secret, dan aturan privasi tersedia?

## 16. Kriteria keberhasilan jangka panjang

Ekosistem membantu aktivitas sehari-hari, bekerja di Android dan laptop, mengelola pekerjaan kompleks, mendukung model lokal dan cloud, dapat diperluas dengan plugin, dan tetap memberi keamanan serta kontrol kepada pengguna.

## Appendix A — Master Development Directive

Agen pengembangan harus membaca PRD dan menganalisis repository sebelum coding; membuat rencana teknis dan milestone kecil; mengutamakan keamanan, modularitas, keandalan, dan maintainability; tidak memodifikasi di luar direktori proyek; menghindari dependency yang tidak perlu; menjalankan test relevan setelah milestone implementasi; memperbarui roadmap dan changelog; serta mendokumentasikan limitasi.

Jangan mengimplementasikan seluruh sistem sekaligus, melewati analisis arsitektur, mengklaim test tanpa menjalankannya, atau menimpa pekerjaan tanpa review. Perubahan destruktif dan perubahan arsitektur besar memerlukan tinjauan terlebih dahulu. Jika requirement ambigu, dokumentasikan ambiguitasnya.
