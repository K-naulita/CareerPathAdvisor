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
- Prasyarat per program studi: TI mengikuti daftar prasyarat SIAKAD (Kurikulum 2023), sedangkan RPL dan RKA memakai prasyarat dari dokumen kurikulum masing-masing (mata kuliah di luar kurikulum prodi memakai prasyarat TI). Ambang prasyarat sistem tetap nilai C (>= 56)
- Aturan R11 (rencana mata kuliah pilihan): tab "Rencana pilihan (CQ9)" ada untuk admin dan peserta. Centang mata kuliah pilihan yang ingin diambil, lalu sistem menilainya terhadap target profesi (sangat sesuai, cukup sesuai, kurang sesuai, atau belum boleh), lengkap dengan saran, profesi yang justru dibantu, alternatif, dan jejak penjelasan. Ini saran, bukan larangan. Rencana contoh bawaan: 8 mahasiswa, 16 rencana (hasil 4 sangat sesuai, 4 cukup sesuai, 7 kurang sesuai, 1 belum boleh); untuk peserta, rencana tersimpan di browser bersama data lainnya.
- Graf penjelasan: tiap rekomendasi mata kuliah (tab Kesenjangan & rekomendasi) dan tiap hasil rencana (tab Rencana pilihan) punya gambar graf yang menunjukkan mahasiswa, target profesi, kompetensi yang kurang, mata kuliah, dan prasyarat yang terpenuhi, lengkap dengan label aturan (R9, R10, R11). Digambar dengan SVG di halaman, tanpa library tambahan. Jejak teks tetap tersedia di bawahnya.
- Folder `data/` berisi sumber JSON, berkas Cypher Neo4j, dan test_ground_truth.py sebagai arsip; website tidak membacanya saat dibuka, karena datanya sudah ada di dalam `index.html`

## Dasbor admin
Pilih mahasiswa per prodi, input manual, dan 11 tab: Kecocokan profesi, Kesenjangan & rekomendasi, Kelayakan MK, Kompetensi, Rencana pilihan (CQ9), RMK relevan, Riwayat prodi (kurikulum asli RPL/RKA beserta padanannya), Semua mahasiswa (filter prodi), Uji ground truth (42 kasus uji dijalankan langsung di browser), Neo4j (sambungan langsung ke database), Aturan R1-R11. Tiap tab admin punya tombol "Lihat query Cypher (Neo4j)" berisi query CQ1-CQ9 dan aturan R1-R11 versi Cypher.

## Halaman depan
Landing page memuat profesi per RMK (8 RMK), mata kuliah pilihan, cara kerja sistem, contoh hasil, dan tombol Masuk/Daftar. Isinya diambil dari knowledge base yang sama dengan dasbor.

## Dasbor pengguna
Profil (nama, NRP/ID, prodi, semester, target, minat) dan riwayat studi; kompetensi dihitung otomatis.
- **Nilai huruf.** Nilai dimasukkan sebagai A, AB, B, BC, C, D, atau E (admin dan peserta). Di dalam sistem huruf disimpan sebagai angka mewakili rentang nilai ITS: A >= 86, AB 76-85, B 66-75, BC 61-65, C 56-60, D 41-55, E <= 40. Batas lulus tetap C.
- **Impor transkrip PDF.** Tombol "Impor transkrip (PDF)" di tab Riwayat studi (peserta) dan di input manual (admin) membaca transkrip dari myITS Academics langsung di browser, tanpa diunggah. Kode mata kuliah dicocokkan dengan knowledge base (nama sebagai cadangan), nilai diisi ke tabel, dan mata kuliah di luar knowledge base dilewati serta dilaporkan. Mata kuliah yang diulang: nilai pertama jadi nilai awal, nilai terakhir jadi nilai ulang. Periksa tabel sebelum dipakai. PDF harus berupa teks (bukan hasil scan). pdf.js dimuat dari CDN cdnjs, jadi butuh internet.
- **Kecocokan profesi.** Tab ini memberi kesimpulan apakah mahasiswa cocok dengan target profesinya dan, bila kurang, profesi yang lebih sesuai. Ambang tampilan (>= 75% cocok, 50-74% cukup cocok, < 50% kurang cocok) adalah pilihan tampilan, bukan aturan R1-R11.

## Catatan
- Akun dan data pengguna disimpan di localStorage browser, bukan di server. Ini demo, bukan autentikasi sungguhan.
- Aturan R1-R11 ditulis ulang di JavaScript dari proyek career-path-advisor dan sudah dicocokkan dengan mesin Python untuk 32 mahasiswa.
- Mata kuliah RPL/RKA tanpa padanan di kurikulum TI dicatat di tab Riwayat prodi tetapi tidak ikut penalaran.
- Nama praktisi, video, dan artikel di halaman publik adalah placeholder.

## Sambungan Neo4j
- Hanya berfungsi dari `index.html` yang dibuka di browser (file lokal atau hosting sendiri). Halaman di link claude.ai memblokir koneksi keluar.
- Prasyarat: jalankan dulu `career_advisor_neo4j.cypher` (graf dasar) di Neo4j. Berkas itu ada di folder `data/`.
- Buka dasbor admin > tab Neo4j > isi URI (bolt://localhost:7687 atau neo4j+s://...), username, kata sandi, database > Hubungkan.
- Fitur: Cek graf dasar, Jalankan inferensi R1-R11 (menghapus dan membuat ulang relasi turunan), Bandingkan Neo4j vs mesin JS (CQ1-CQ4, CQ8, CQ9, status kelayakan per mahasiswa, dan jumlah relasi turunan), dan tombol "Jalankan di Neo4j" di tiap blok query CQ.
- Driver neo4j-driver dimuat dari CDN jsDelivr saat tombol Hubungkan ditekan (butuh internet). Kata sandi tidak disimpan.
- Perbaikan untuk produksi: jangan taruh kredensial di front-end; pakai backend perantara.

- Setelah pembaruan prasyarat per prodi, muat ulang graf di Neo4j (database kosong): jalankan `data/career_advisor_neo4j.cypher`, lalu `data/career_advisor_neo4j_aturan.cypher` (atau tombol inferensi di tab Neo4j). File inferensi statis lama sudah dibuang. Hasil yang diharapkan: BELUM_BOLEH_AMBIL 334, TIDAK_DIKETAHUI 4, BOLEH_AMBIL 2510, REKOMENDASI_MK 68, SANGAT_SESUAI 4, CUKUP_SESUAI 4, KURANG_SESUAI 7 (total relasi turunan 6.759). File aturan sekarang juga memuat relasi masukan RENCANA_AMBIL; jalankan ulang bila sebelumnya sudah memuat versi lama.
