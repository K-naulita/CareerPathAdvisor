# career path

Website Career Path Advisor Informatika ITS (desktop) dengan palet Raspberry Rose #F2619C, Soft Lilac #E7BEF8, Blueberry Milk #93ABD9, dan Lemon Cream #EDE986. Tersedia tema terang dan gelap: tombol bulat kecil di pojok kanan atas navbar (pilihan disimpan di browser; bila belum pernah dipilih, mengikuti pengaturan sistem). Logo career path dan logo delapan laboratorium sudah tertanam di `index.html`, termasuk favicon.

## Cara membuka
Buka `index.html` di browser. Tidak perlu instalasi atau server. Butuh internet untuk memuat font Google Fonts (ada font cadangan jika offline).

## Akun demo
- Admin: username `admin`, kata sandi `admin123`
- Peserta demo: email `peserta@jalur.id`, kata sandi `peserta123` (sudah berisi contoh riwayat studi semester 1-2)
- Pengguna lain: daftar lewat tombol "Daftar Gratis"

## Data (tertanam di index.html)
- 94 mata kuliah (89 kurikulum S1 Teknik Informatika ITS 2023-2028 + 5 mata kuliah khas RPL/RKA tanpa padanan TI: Analisis dan Perancangan Sistem Informasi, Metode Formal, Pengujian Perangkat Lunak, Kecerdasan Komputasional, Visualisasi Informasi), 26 profesi, 60 kompetensi
- Sumber pengetahuan S1-S8: S1 Module Handbook TI, S2 halaman laboratorium, S3 SFIA 9, S4 SKKNI, S5 lowongan kerja, S6 daftar prasyarat SIAKAD (TI), S7 dokumen kurikulum RPL, S8 dokumen kurikulum RKA, plus riwayat studi (INPUT). Setiap rekomendasi, rencana, dan status kelayakan menampilkan alasannya dalam bahasa biasa beserta sumbernya.
- 32 mahasiswa contoh: M01-M17 (TI) dan D01-D15 (TI, RPL, RKA)
- 3 kasus pengambilan ulang, batas lulus 56
- Prasyarat per program studi: TI mengikuti daftar prasyarat SIAKAD (Kurikulum 2023), sedangkan RPL dan RKA memakai prasyarat dari dokumen kurikulum masing-masing (mata kuliah di luar kurikulum prodi memakai prasyarat TI). Ambang prasyarat sistem tetap nilai C (>= 56). Mata kuliah yang wajib di prodi mahasiswa (daftar `wp` di data) dianggap kompetensi dasar untuk kecocokan spesifik dan tidak direkomendasikan sebagai mata kuliah pilihan (R10, R11)
- Aturan R11 (rencana mata kuliah pilihan): tab "Rencana pilihan (CQ9)" ada untuk admin dan peserta. Centang mata kuliah pilihan yang ingin diambil, lalu sistem menilainya terhadap target profesi (sangat sesuai, cukup sesuai, kurang sesuai, atau belum boleh), lengkap dengan saran, profesi yang justru dibantu, alternatif, serta alasan dan sumbernya. Ini saran, bukan larangan. Rencana contoh bawaan: 8 mahasiswa, 16 rencana (hasil 3 sangat sesuai, 4 cukup sesuai, 7 kurang sesuai, 1 belum boleh, 1 wajib di prodi: Text Mining untuk D12 RKA); untuk peserta, rencana tersimpan di browser bersama data lainnya.
- Graf penjelasan: tiap rekomendasi mata kuliah (tab Kesenjangan & rekomendasi) dan tiap hasil rencana (tab Rencana pilihan) punya gambar graf yang menunjukkan mahasiswa, target profesi, kompetensi yang kurang, mata kuliah, dan prasyarat yang terpenuhi, Digambar dengan SVG di halaman, tanpa library tambahan. Di atasnya ada daftar "Alasan dan sumber" dalam bahasa biasa. Kode aturan dan query tidak ditampilkan ke pengguna; admin hanya melihat label aturan kecil (mis. R10) di samping tiap alasan.
- Folder `data/` berisi sumber JSON, berkas Cypher Neo4j, dan test_ground_truth.py sebagai arsip; website tidak membacanya saat dibuka, karena datanya sudah ada di dalam `index.html`

## Dasbor admin
Pilih mahasiswa per prodi, input manual (dengan pilihan prodi), dan 11 tab: Kecocokan profesi, Kesenjangan & rekomendasi, Kelayakan MK, Kompetensi, Rencana pilihan (CQ9), RMK relevan, Riwayat prodi (kurikulum asli RPL/RKA beserta padanannya), Semua mahasiswa (filter prodi), Uji ground truth (50 kasus uji dijalankan langsung di browser), Neo4j (sambungan langsung ke database), Aturan (R1-R11 dalam kalimat JIKA ... MAKA ...). Query Cypher tidak lagi ditampilkan di halaman; bentuk formalnya ada di folder `data/`.

## Dasbor pengguna
Profil (nama, NRP/ID, prodi, semester, target, minat) dan riwayat studi; kompetensi dihitung otomatis. Daftar mata kuliah mengikuti prodi yang dipilih. Nilai huruf dihitung sebagai batas bawah rentangnya (A 86, AB 76, B 66, BC 61, C 56, D 41, E 0). Mata kuliah berstatus "Sedang berjalan" diperlakukan sebagai ditempuh tanpa nilai, jadi mata kuliah lanjutannya berstatus "tidak diketahui" (R7), bukan "tidak terpenuhi".

## Catatan
- Akun dan data pengguna disimpan di localStorage browser, bukan di server. Ini demo, bukan autentikasi sungguhan.
- Aturan R1-R11 ditulis ulang di JavaScript dari proyek career-path-advisor dan sudah dicocokkan dengan mesin Python untuk 32 mahasiswa.
- Mata kuliah RPL/RKA tanpa padanan di kurikulum TI dimodelkan sebagai mata kuliah khas prodi dan ikut penalaran.
- Kecocokan profesi menampilkan dua ukuran: kesiapan (kecocokan keseluruhan) dan arah minat (kecocokan spesifik, peringkat). Bila semua kompetensi masih dari mata kuliah wajib, sistem tidak menyarankan profesi lain.
- Status "tidak terpenuhi" diberi keterangan: "perlu mengulang prasyarat" (ada prasyarat tidak lulus) atau "prasyarat belum ditempuh".

## Sambungan Neo4j
- Hanya berfungsi dari `index.html` yang dibuka di browser (file lokal atau hosting sendiri). Halaman di link claude.ai memblokir koneksi keluar.
- Prasyarat: jalankan dulu `career_advisor_neo4j.cypher` (graf dasar) di Neo4j. Berkas itu tidak termasuk di zip ini.
- Buka dasbor admin > tab Neo4j > isi URI (bolt://localhost:7687 atau neo4j+s://...), username, kata sandi, database > Hubungkan.
- Fitur: Cek graf dasar, Jalankan inferensi R1-R11 (menghapus dan membuat ulang relasi turunan), Bandingkan Neo4j vs mesin JS (CQ1-CQ4, CQ8, CQ9, status kelayakan per mahasiswa, dan jumlah relasi turunan).
- Driver neo4j-driver dimuat dari CDN jsDelivr saat tombol Hubungkan ditekan (butuh internet). Kata sandi tidak disimpan.
- Perbaikan untuk produksi: jangan taruh kredensial di front-end; pakai backend perantara.

- Setelah pembaruan prasyarat per prodi, muat ulang graf di Neo4j (database kosong): jalankan `data/career_advisor_neo4j.cypher`, lalu `data/career_advisor_neo4j_aturan.cypher` (atau tombol inferensi di tab Neo4j). File inferensi statis lama sudah dibuang. Hasil yang diharapkan (revisi Desember 2026): MENEMPUH 1010, ADA_DATA_NILAI 1006, LULUS 1002, MEMILIKI_KOMPETENSI 754, BELUM_BOLEH_AMBIL 334, TIDAK_DIKETAHUI 4, BOLEH_AMBIL 2670, KURANG_KOMPETENSI 96, REKOMENDASI_MK 60, SANGAT_SESUAI 3, CUKUP_SESUAI 4, KURANG_SESUAI 7 (total relasi turunan 6.950). Graf dasar sekarang punya Bagian 5 (5 mata kuliah khas prodi + atribut wajibProdi), jadi muat ulang di database kosong. File aturan sekarang juga memuat relasi masukan RENCANA_AMBIL; jalankan ulang bila sebelumnya sudah memuat versi lama.

## Revisi Desember 2026
Ringkasan perubahan dan hal yang perlu disamakan di proyek Python serta laporan ada di `CATATAN_REVISI.md`.
