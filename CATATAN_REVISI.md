# Catatan revisi — Desember 2026

## 1. Keputusan yang diambil (saling mendukung)

| Masalah sebelumnya | Keputusan | Dampak pada aturan |
|---|---|---|
| Sumber S1–S5 tidak muncul di web | Setiap fakta punya kode sumber. Ditambah S6 (daftar prasyarat SIAKAD TI), S7 (kurikulum RPL), S8 (kurikulum RKA). Setiap alasan menampilkan sumbernya. | Tidak ada |
| Mata kuliah wajib RPL/RKA ikut dihitung sebagai "pembeda minat" | Kompetensi dasar dihitung **per prodi** dari daftar mata kuliah wajib prodi (`wp`). | CQ2 |
| Mata kuliah pilihan TI yang wajib di RPL/RKA direkomendasikan sebagai pilihan | MataKuliahPilihan dibaca per prodi: yang wajib di prodi mahasiswa tidak masuk R10/R11. Tab Kesenjangan menulis "akan diperoleh dari mata kuliah wajib …". | R10, R11 |
| Mata kuliah RPL/RKA tanpa padanan TI diabaikan | Dimodelkan sebagai mata kuliah khas prodi (5 mata kuliah) beserta kompetensinya. | R1–R4 |
| Semester awal disarankan profesi acak (mis. GIS Analyst) | Bila belum ada kompetensi pembeda, sistem menulis "Arah minat belum terlihat" dan tidak menyarankan profesi lain. | Tampilan CQ2 |
| Peringkat memakai spesifik, pesan memakai keseluruhan | Dua ukuran ditampilkan terpisah: **kesiapan** (keseluruhan; tinggi/sedang/rendah) dan **arah minat** (spesifik + peringkat). | Tampilan CQ2 |
| "Tidak terpenuhi" mencampur dua hal | Tetap 3 status (syarat PPT), dengan keterangan "perlu mengulang prasyarat" (R6 di rantai) atau "prasyarat belum ditempuh" (R5). | Tampilan CQ5 |
| Mata kuliah "sedang berjalan" dianggap belum ditempuh | Diperlakukan sebagai **menempuh tanpa nilai**. Mata kuliah lanjutannya menjadi "tidak diketahui" (R7). | R1, R7 |
| Nilai huruf diubah ke angka karangan (C → 58) | Nilai huruf = batas bawah rentang (A 86, AB 76, B 66, BC 61, C 56, D 41, E 0); di penjelasan ditampilkan sebagai huruf. | R3 |
| R8 juga memberi "boleh" untuk mata kuliah yang sudah ditempuh | Dipertahankan dan didokumentasikan: "boleh" berarti prasyarat terpenuhi, termasuk bila ingin mengulang. R10/R11 tetap mensyaratkan ¬menempuh. | Tidak ada |
| Label AJK vs nama TJKSC, ejaan "karir" | Nama RMK: "Teknologi Jaringan dan Keamanan Siber Cerdas (NETICS)" dengan kode AJK sesuai logo lab; "karier" (KBBI). | Tidak ada |
| Kode aturan, query Cypher, dan jejak predikat tampil ke pengguna | Diganti daftar "Alasan dan sumber" dalam kalimat biasa. Tab Aturan memakai kalimat JIKA … MAKA …. Label aturan kecil (R9, R10) hanya muncul untuk admin. | Tidak ada |

## 2. Angka baru (sudah dihitung ulang oleh mesin JS di web)

- Graf dasar: 94 MataKuliah, 32 Mahasiswa, 1013 Pengambilan.
- Relasi turunan: MENEMPUH 1010, ADA_DATA_NILAI 1006, LULUS 1002, MEMILIKI_KOMPETENSI 754, BELUM_BOLEH_AMBIL 334, TIDAK_DIKETAHUI 4, BOLEH_AMBIL 2670, KURANG_KOMPETENSI 96, REKOMENDASI_MK 60, SANGAT_SESUAI 3, CUKUP_SESUAI 4, KURANG_SESUAI 7 (total 6950).
- Uji ground truth di web: 50 kasus (42 lama, T42 disesuaikan, ditambah T43–T50), semuanya lolos.

## 3. Yang perlu disamakan di luar zip ini

1. **Proyek Python (`career-advisor`, tidak ada di zip):**
   - `kb/data.py`: tambah 5 mata kuliah khas prodi (atribut `prodi`, sumber S7/S8), sumber S6–S8, dan daftar wajib per prodi. Isinya ada di `data/data_knowledge_base.json` (`mata_kuliah[*].khas_prodi`, `wajib_prodi`).
   - `advisor/engine.py`: pada R10 dan R11, tambahkan syarat mata kuliah tidak wajib di prodi mahasiswa.
   - `advisor/queries.py`: `kompetensi_dasar(prodi)` per prodi, dan status `wajib_prodi` pada CQ9.
   - Mata kuliah sedang berjalan diisi sebagai nilai `None`.
   - Setelah itu jalankan `pytest -q`. Kasus baru T43–T50 sudah ada di `data/test_ground_truth.py`.
2. **Ontologi OWL:** bangkitkan ulang. Jumlah individu dan angka Pellet R1–R4 ikut berubah (MENEMPUH 1010, ADA_DATA_NILAI 1006, LULUS 1002, MEMILIKI_KOMPETENSI 754).
3. **Laporan:** perbarui bagian sumber (S1–S8), rumusan R10/R11 ("MataKuliahPilihan bagi prodi mahasiswa"), definisi kecocokan (kesiapan vs arah minat), dan tabel hasil pengujian (50 kasus).
4. **Neo4j:** muat ulang di database kosong. Jalankan `career_advisor_neo4j.cypher` (Bagian 5 baru ada di akhir file), lalu `career_advisor_neo4j_aturan.cypher`. Query Cypher yang berubah adalah R10, R11a–c, CQ2, dan CQ9a. Perubahan ini belum dijalankan di Neo4j sungguhan, jadi cek dulu angkanya dengan tombol *Bandingkan* di tab Neo4j.
