# Autonomous AI Agent Ecosystem

Asisten AI bergaya Jarvis dengan AI Core lokal di laptop yang dapat mengendalikan laptop dan ponsel Android terhubung melalui kemampuan berizin, dengan persetujuan dan kontrol manusia.

**Status:** Early development — Core lokal dan tool workspace pertama tersedia; UI desktop, agent Android, dan integrasi perangkat belum tersedia.

## Dokumentasi

- [PRD](PRD.md): visi, kebutuhan produk, ruang lingkup MVP, dan kriteria keberhasilan.
- [Roadmap](ROADMAP.md): tahapan dan milestone pengembangan.
- [Architecture](docs/ARCHITECTURE.md): arsitektur yang diusulkan dan keputusan yang masih terbuka.
- [Security](docs/SECURITY.md): prinsip keamanan dan batas otorisasi.
- [API specification](docs/API_SPECIFICATION.md): kontrak API konseptual untuk MVP.
- [AI Core](docs/AI_CORE.md): planner, model routing, memory, dan orkestrasi.
- [Desktop Agent](docs/DESKTOP_AGENT.md): ruang lingkup agen desktop.
- [Android Agent](docs/ANDROID_AGENT.md): ruang lingkup companion Android.
- [Development guide](docs/DEVELOPMENT_GUIDE.md): milestone, verifikasi, dan aturan kontribusi teknis.
- [Changelog](CHANGELOG.md): perubahan dokumentasi dan produk.

## Arah produk

AI Core dan orkestrasi berjalan lokal di laptop. Agent desktop dan Android terhubung ke Core tersebut. Model cloud boleh digunakan sebagai opsi, tetapi bukan syarat agar Core beroperasi. Kontrol perangkat selalu tunduk pada API/izin resmi OS, approval tindakan sensitif, dan Emergency Stop.

## Sasaran MVP

Menerima instruksi, menghasilkan rencana, menunggu persetujuan untuk tindakan yang memerlukannya, menjalankan tool terbatas di perangkat terhubung, menampilkan status, menyediakan Emergency Stop, dan mencatat audit. Prioritas kemampuan Android dan batas tool desktop masih perlu ditetapkan.

## Status implementasi

Core awal menyediakan API task, planner Ollama lokal, daftar/baca file dalam workspace, pembuatan file baru dengan approval, audit, dan Emergency Stop. Tidak ada overwrite, delete, atau shell. Ollama/model perlu dipasang terpisah; set `AGENT_CORE_WORKSPACE` untuk mengaktifkan tool file. Lihat [ROADMAP.md](ROADMAP.md) untuk status milestone.
