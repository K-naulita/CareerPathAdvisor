# career path

Website career path (desktop) dengan palet Raspberry Rose #F2619C, Soft Lilac #E7BEF8, Blueberry Milk #93ABD9, dan Lemon Cream #EDE986.

## Cara membuka
Buka `index.html` di browser. Tidak perlu instalasi atau server. Butuh internet untuk memuat font Google Fonts (ada font cadangan jika offline).

## Akun demo
- Admin: username `admin`, kata sandi `admin123`
- Peserta demo: email `peserta@jalur.id`, kata sandi `peserta123` (sudah berisi contoh riwayat studi semester 1-2)
- Pengguna lain: daftar lewat tombol "Daftar Gratis"

## Data (tertanam di index.html)
- 89 mata kuliah, 26 profesi, 60 kompetensi (Kurikulum S1 Teknik Informatika ITS 2023-2028)
- 32 mahasiswa contoh: M01-M17 (TI) dan D01-D15 (TI, RPL, RKA)
- 3 kasus pengambilan ulang, batas lulus 56
- Folder `data/` berisi sumber JSON, berkas Cypher Neo4j, dan test_ground_truth.py sebagai arsip; website tidak membacanya saat dibuka, karena datanya sudah ada di dalam `index.html`

## Dasbor admin
Pilih mahasiswa per prodi, input manual, dan 10 tab: Kecocokan profesi, Kesenjangan & rekomendasi, Kelayakan MK, Kompetensi, RMK relevan, Riwayat prodi (kurikulum asli RPL/RKA beserta padanannya), Semua mahasiswa (filter prodi), Uji ground truth (25 kasus uji dijalankan langsung di browser), Neo4j (sambungan langsung ke database), Aturan R1-R10. Tiap tab admin punya tombol "Lihat query Cypher (Neo4j)" berisi query CQ1-CQ8 dan aturan R1-R10 versi Cypher.

## Dasbor pengguna
Profil (nama, NRP/ID, prodi, semester, target, minat) dan riwayat studi; kompetensi dihitung otomatis.

## Catatan
- Akun dan data pengguna disimpan di localStorage browser, bukan di server. Ini demo, bukan autentikasi sungguhan.
- Aturan R1-R10 ditulis ulang di JavaScript dari proyek career-path-advisor dan sudah dicocokkan dengan mesin Python untuk 32 mahasiswa.
- Mata kuliah RPL/RKA tanpa padanan di kurikulum TI dicatat di tab Riwayat prodi tetapi tidak ikut penalaran.
- Nama praktisi, video, dan artikel di halaman publik adalah placeholder.

## Sambungan Neo4j
- Hanya berfungsi dari `index.html` yang dibuka di browser (file lokal atau hosting sendiri). Halaman di link claude.ai memblokir koneksi keluar.
- Prasyarat: jalankan dulu `career_advisor_neo4j.cypher` (graf dasar) di Neo4j. Berkas itu tidak termasuk di zip ini.
- Buka dasbor admin > tab Neo4j > isi URI (bolt://localhost:7687 atau neo4j+s://...), username, kata sandi, database > Hubungkan.
- Fitur: Cek graf dasar, Jalankan inferensi R1-R10 (menghapus dan membuat ulang relasi turunan), Bandingkan Neo4j vs mesin JS (CQ1-CQ4, CQ8, status kelayakan), dan tombol "Jalankan di Neo4j" di tiap blok query CQ.
- Driver neo4j-driver dimuat dari CDN jsDelivr saat tombol Hubungkan ditekan (butuh internet). Kata sandi tidak disimpan.
- Perbaikan untuk produksi: jangan taruh kredensial di front-end; pakai backend perantara.
