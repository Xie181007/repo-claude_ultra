# Rancangan Android Agent

**Status:** Arah produk dipilih: Android Agent terhubung ke AI Core lokal pada laptop dan ditujukan untuk melakukan tindakan perangkat yang disetujui. Belum ada aplikasi Android.

## Sasaran MVP

Aplikasi Kotlin + Jetpack Compose MVP dimulai sebagai companion: memasangkan perangkat, mengirim instruksi, dan menampilkan task/plan/status dari Core lokal di laptop. Kontrol ponsel yang lebih luas menyusul setelah fitur prioritas dipilih. Aplikasi hanya meminta izin Android yang dibutuhkan dan menggunakan API resmi.

## Batas kemampuan

Android OS tetap menentukan akses aplikasi. Agen tidak boleh melewati sandbox aplikasi, izin runtime, atau pembatasan background. Akses notifikasi, file, mikrofon, kalender, pesan, atau aplikasi lain harus memiliki tujuan, izin platform, UI disclosure, dan opsi pencabutan yang jelas. Kemampuan Jarvis harus dibangun bertahap berdasarkan API yang benar-benar tersedia; tidak semua aplikasi atau tindakan dapat dikendalikan oleh aplikasi pihak ketiga.

## Konektivitas

Pairing, penemuan alamat Core, autentikasi perangkat, perlindungan transport, rotasi/revokasi token, dan mode offline perlu ditetapkan. Jangan menyimpan kredensial dalam plaintext atau menaruh token pada log. Koneksi gagal tidak boleh menyebabkan izin atau kontrol approval dilonggarkan.

## Kebutuhan kualitas

Tangani lifecycle dan koneksi terputus, gunakan kerja background hanya jika sesuai batas Android, tampilkan status izin dan sinkronisasi, serta sediakan kontrol untuk memutuskan koneksi dan menghentikan task. Pilihan voice input dan retensi audio masih terbuka.
