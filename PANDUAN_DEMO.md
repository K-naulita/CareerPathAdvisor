# Panduan demo Career Path Advisor

Durasi sasaran: 8–10 menit. Semua angka di bawah sudah saya jalankan ulang (Python, JavaScript di web, dan Neo4j pada screenshot laporan) dan hasilnya sama.

## 1. Persiapan (lakukan 15 menit sebelum demo)

| Hal | Cara |
|---|---|
| Web | Buka `index.html` di Chrome dari folder zip (tanpa server). Perlu internet hanya untuk font; ada font cadangan bila offline. |
| Login admin | `admin` / `admin123` (tombol **Masuk** di pojok kanan atas) |
| Login mahasiswa | `peserta@jalur.id` / `peserta123` |
| Neo4j | Nyalakan Neo4j 5.x (database kosong). Jalankan `data/career_advisor_neo4j.cypher`, lalu `data/career_advisor_neo4j_aturan.cypher` (`cypher-shell -u neo4j -p <password> -f <berkas>` atau tempel ke Neo4j Browser). Cek: `MATCH ()-[r]->() WHERE r.turunan = true RETURN count(r)` harus **6950**. |
| Python | `cd career-advisor && pip install -r requirements.txt && python demo.py` dan `pytest -q`. Kasus T42–T50 baru lolos setelah engine Python diberi perubahan yang sama dengan web (lihat `CATATAN_REVISI.md`). `python verify_swrl.py` butuh Java 11–21. |
| Cadangan | Siapkan screenshot Gambar 3.3, 4.7, 5.1 di laporan bila Neo4j atau internet bermasalah. Situs online tidak bisa menyambung ke Neo4j lokal, jadi demo Neo4j pakai `index.html` lokal. |

Cek cepat sebelum mulai: login admin, buka tab **Uji ground truth**, harus tertulis **50 dari 50 lolos**.

## 2. Alur demo

**Pembuka (30 detik).** Masalah: mahasiswa sulit tahu kompetensi, kesenjangan, dan mata kuliah yang boleh diambil. LLM saja bisa mengabaikan prasyarat atau berubah jawaban. Solusi: sistem berbasis pengetahuan dengan ontologi OWL, aturan R1–R11, dan penjelasan yang menyebutkan alasan serta sumbernya.

**Halaman depan (30 detik, sebelum login).** Buka `index.html`. Klik salah satu logo laboratorium (mis. AJK/NETICS) untuk menunjukkan profesi per RMK, kompetensi intinya, dan mata kuliah pilihannya. Semua isi halaman ini berasal dari knowledge base yang sama.

**Langkah 1 – Pengetahuan (1 menit).** Tunjukkan Gambar 2.1 di laporan atau `career_advisor.owl` di Protégé: 8 kelas, 1.216 individu, setiap fakta punya anotasi sumber (S1–S5). Sebutkan 94 mata kuliah (89 TI + 5 khas RPL/RKA), 60 kompetensi, 26 profesi, 32 mahasiswa contoh, dan sumber S1–S8.

**Langkah 2 – Kecocokan profesi, CQ2 (1 menit).** Dasbor admin, pilih **M01 Andi**, tab *Kecocokan profesi*. Harapan: pesan **"Data Scientist paling sejalan dengan profilmu"**, kesiapan 75% (tinggi), kecocokan spesifik 50%, peringkat 1 dari 26. Untuk Bunga (M02) pesannya "Profilmu saat ini lebih condong ke profesi lain": kesiapan Cyber Security Engineer 54,5% (sedang), tetapi mata kuliah pilihannya lebih sejalan dengan Network Engineer. Untuk Citra (M03) pesannya "Arah minat belum terlihat": semua kompetensinya masih dari mata kuliah wajib, jadi sistem tidak menyarankan profesi lain. Jelaskan dua ukuran ini: kesiapan = semua kompetensi; arah minat = hanya kompetensi yang tidak diberikan mata kuliah wajib **prodi mahasiswa itu** (untuk RKA, mis. deep learning dihitung dasar).

**Langkah 3 – Kesenjangan dan rekomendasi, CQ3/CQ4/CQ7 (2 menit).** Pilih **M02 Bunga** (target Cyber Security Engineer), tab *Kesenjangan & rekomendasi*. Harapan: kurang **Keamanan aplikasi** dan **Keamanan jaringan** (inti) serta **Forensik digital** (pendukung); rekomendasi Keamanan Aplikasi, Keamanan Jaringan, Forensik Digital. Buka "Alasan dan sumber": tiap langkah ditulis dalam kalimat biasa dengan sumbernya (SFIA 9, Module Handbook, daftar prasyarat SIAKAD, riwayat studi). Graf penjelasan ada di bawahnya.

**Langkah 4 – Prasyarat berantai, CQ5 (1 menit).** Pilih **M03 Citra**, tab *Kelayakan mata kuliah*. Harapan: Keamanan Jaringan dan Keamanan Aplikasi berstatus **tidak terpenuhi · perlu mengulang prasyarat**, dengan yang perlu dilakukan **Sistem Operasi (tidak lulus, perlu diulang)**. Bandingkan dengan Kualitas Perangkat Lunak yang berstatus **tidak terpenuhi · prasyarat belum ditempuh** (cukup ambil Perancangan Perangkat Lunak dulu).

**Langkah 5 – Data belum tersedia, CQ8 (1 menit).** Pilih **M04 Dimas**. Harapan: Data Mining, Deep Learning, serta Pengolahan Citra dan Visi Komputer berstatus **tidak diketahui** (bukan "tidak boleh") karena nilai Pembelajaran Mesin belum diinput. Ini memenuhi syarat PPT untuk membedakan "belum memenuhi syarat" dari "data belum tersedia".

**Langkah 6 – Rencana mata kuliah pilihan, CQ9 (1 menit).** Pilih **M12 Lukman** (semester 4, target Backend), tab *Rencana pilihan*. Harapan: **Pemrograman Berbasis Antarmuka sangat sesuai (R11a)**; **Game Engine kurang sesuai (R11c)**, lebih membantu Game Developer dan AR/VR (XR) Developer. Lalu **M03**: Keamanan Jaringan *belum boleh diambil*. Tambahan lintas prodi: **D12** (RKA) Text Mining berstatus *wajib di prodimu*, dan **D13** (RKA) tidak direkomendasikan Deep Learning karena mata kuliah itu wajib di RKA (tab Kesenjangan menulis "akan diperoleh dari mata kuliah wajib").

**Langkah 7 – Pengujian (1 menit).** Tab *Uji ground truth*: 50 dari 50 lolos. Ground truth ditulis manual dari kurikulum, bukan dari keluaran mesin. Di terminal: `pytest -q` (setelah engine Python disamakan).

**Langkah 8 – Validasi silang (1 menit).** Tab *Neo4j*: Hubungkan, *Cek graf dasar*, *Bandingkan Neo4j vs mesin JS*. Harapan: semua relasi **sama** (1010 / 1006 / 1002 / 754 / 334 / 4 / 2670 / 96 / 60 / 3 / 4 / 7, total 6950). Sebutkan juga Pellet untuk SWRL R1–R4 (`python verify_swrl.py`; angkanya ikut berubah setelah ontologi dibangkitkan ulang dengan 5 mata kuliah khas prodi).

**Penutup (30 detik).** Capaian dibanding target PPT: 9 CQ (target >5), 6 skenario (>3), 50 test case (>10), lebih dari 1.200 individu (≥50), 11 aturan. Sebutkan batasan secara jujur (lihat bagian 3).

## 3. Antisipasi pertanyaan

- **Mengapa ambang prasyarat C (≥ 56), padahal Peraturan Akademik menyebut D?** Disengaja agar konsisten dengan syarat kelulusan (minimal C) dan definisi kompetensi pada R3/R4. Dampaknya dicatat di Subbab 5.5 dan 5.6.
- **Apakah ground truth independen?** Ditulis manual dari kurikulum dan aturan tanpa menjalankan mesin, tetapi tetap bersumber dari KB yang sama, sehingga membuktikan konsistensi implementasi, bukan kebenaran isi pengetahuan (Subbab 5.6 butir 1).
- **Bobot inti 2 dan pendukung 1 dari mana?** Asumsi kerja berdasarkan SFIA 9 dan pengamatan lowongan entry-level; belum dikalibrasi.
- **Dari mana pengelompokan RMK?** Dari daftar mata kuliah pada halaman delapan laboratorium bidang minat di situs departemen dan materi pengenalan dosen; handbook tidak memuatnya. Keterbatasan: satu mata kuliah hanya ditempatkan di satu RMK walau ada yang tercantum di dua lab (mis. Analisis Data Multivariat di KCV dan PKT).
- **Mata kuliah RPL/RKA yang tidak ada di TI bagaimana?** Dimodelkan sebagai mata kuliah khas prodi (sumber: dokumen kurikulum prodi) beserta kompetensinya, jadi ikut penalaran. Mata kuliah yang wajib di prodi mahasiswa tidak direkomendasikan sebagai pilihan dan dihitung sebagai kompetensi dasar.
- **Kenapa nilai huruf C dihitung 56?** Nilai huruf diubah ke batas bawah rentangnya agar tidak mengarang angka; batas lulus tetap C.
- **Mengapa web tidak memakai database?** Web berjalan penuh di browser dengan aturan yang sama dalam JavaScript (dicocokkan dengan Python untuk 32 mahasiswa); Neo4j dipakai untuk visualisasi graf dan pembanding inferensi.
- **Apa bedanya dengan LLM?** Aturan eksplisit, hasil deterministik, setiap kesimpulan punya jejak ke fakta dan sumber; prasyarat tidak bisa terlewat.
- **Mengapa R5–R11 tidak ada di OWL?** Mengandung negasi (negation as failure), tidak dapat diekspresikan sebagai SWRL; berjalan di rule engine dan Cypher (Subbab 3.2).

## 4. Pembagian peran (isi sesuai kelompok)

Seluruh anggota harus memahami sistem dan kontribusinya (syarat PPT). Bagi demo menjadi: pengetahuan dan ontologi, aturan dan inferensi, web, serta pengujian dan evaluasi.

## 5. Impor transkrip PDF (opsional)

Login peserta (`peserta@jalur.id` / `peserta123`) → tab **Riwayat studi saya** → **Impor transkrip (PDF)** → pilih transkrip dari myITS Academics. Tabel terisi dengan nilai huruf, dan kompetensi serta rekomendasi langsung dihitung. Fitur ini memuat pdf.js dari CDN, jadi butuh internet; siapkan cadangan (input manual atau mahasiswa contoh) bila koneksi bermasalah. PDF hasil scan atau foto tidak terbaca.
