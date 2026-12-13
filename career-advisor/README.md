# Career Path Advisor Informatika ITS

Sistem berbasis pengetahuan (Final Project RSBP EF234505, Opsi A) yang menyimpulkan kecocokan profesi, kesenjangan kompetensi, kelayakan mengambil mata kuliah, dan rekomendasi mata kuliah pilihan bagi mahasiswa S1 Teknik Informatika ITS, lengkap dengan jejak penjelasan.

Kelompok: Kartika Nana Naulita (5025241021), Safa Mashita (5025241022), Devina Balqis Aurora (5025241034), Via Hana Nurma Putri (5025241048).

## Arsitektur

```
Antarmuka (Streamlit, app.py)
        │
Mesin penalaran (advisor/)
  ├─ tahap 1  R1–R4   aturan SWRL di ontologi (diverifikasi dengan Pellet)
  ├─ tahap 2–8 R5–R11 rule engine Python bertingkat (negation as failure)
  ├─ CQ2, CQ6         agregasi SPARQL (rdflib)
  └─ CQ7              jejak penjelasan dari trace aturan
        │
Knowledge base (kb/career_advisor.owl, dibangkitkan dari kb/data.py)
```

## Struktur folder

| Path | Isi |
|---|---|
| `kb/data.py` | Hasil akuisisi pengetahuan: RMK, kompetensi, mata kuliah, profesi, mahasiswa contoh, beserta kode sumber S1–S5 |
| `kb/build_ontology.py` | Membangkitkan ontologi OWL + aturan SWRL R1–R4 |
| `kb/career_advisor.owl` | Knowledge base (RDF/XML), bisa dibuka di Protégé |
| `advisor/kb_loader.py` | Memuat ontologi ke struktur Python |
| `advisor/engine.py` | Rule engine R1–R11 bertingkat + trace |
| `advisor/queries.py` | Jawaban CQ1–CQ9, SPARQL, penjelasan |
| `app.py` | Antarmuka Streamlit |
| `demo.py` | Demo lima skenario inferensi di terminal |
| `verify_swrl.py` | Menjalankan SWRL R1–R4 dengan Pellet dan membandingkan dengan Python |
| `tests/` | 10 uji unit + 42 test case ground truth (52 uji) |

## Menjalankan

```bash
pip install -r requirements.txt
python kb/build_ontology.py      # bangun ulang ontologi jika kb/data.py diubah
python demo.py                   # lima skenario inferensi
python verify_swrl.py            # butuh Java (JDK 11–21)
pytest -q
streamlit run app.py             # buka http://localhost:8501 ; ?mhs=M03 untuk langsung memilih mahasiswa
```

Catatan: `owlready2` dipatok ke 0.47 karena versi 0.51 membawa patch Pellet yang memerlukan Java 25.

## Aturan

| Aturan | Bentuk | Tahap |
|---|---|---|
| R1 | Pengambilan(?e) ∧ olehMahasiswa(?e,?m) ∧ padaMataKuliah(?e,?mk) → menempuh(?m,?mk) | 1 (SWRL) |
| R2 | … ∧ nilaiAkhir(?e,?n) → adaDataNilai(?m,?mk) | 1 (SWRL) |
| R3 | … ∧ nilaiAkhir(?e,?n) ∧ ?n ≥ batasLulus → lulus(?m,?mk) | 1 (SWRL) |
| R4 | lulus(?m,?mk) ∧ mengajarkan(?mk,?k) → memilikiKompetensi(?m,?k) | 1 (SWRL) |
| R5 | Mahasiswa(?m) ∧ prodi(?m,?d) ∧ prasyarat(?y,?z,?d) ∧ ¬menempuh(?m,?z) → belumBolehAmbil(?m,?y) | 2 |
| R6 | Mahasiswa(?m) ∧ prodi(?m,?d) ∧ prasyarat(?y,?z,?d) ∧ adaDataNilai(?m,?z) ∧ ¬lulus(?m,?z) → belumBolehAmbil(?m,?y) | 2 |
| R9 | Mahasiswa(?m) ∧ targetProfesi(?m,?p) ∧ membutuhkan(?p,?k) ∧ ¬memilikiKompetensi(?m,?k) → kurangKompetensi(?m,?k) | 2 |
| R7 | … ∧ prasyarat(?y,?z,?d) ∧ menempuh(?m,?z) ∧ ¬adaDataNilai(?m,?z) ∧ ¬belumBolehAmbil(?m,?y) → tidakDiketahui(?m,?y) | 3 |
| R8 | Mahasiswa(?m) ∧ MataKuliah(?y) ∧ ¬belumBolehAmbil(?m,?y) ∧ ¬tidakDiketahui(?m,?y) → bolehAmbil(?m,?y) | 4 |
| R10 | kurangKompetensi(?m,?k) ∧ mengajarkan(?mk,?k) ∧ MataKuliahPilihan(?mk) ∧ ¬menempuh(?m,?mk) ∧ bolehAmbil(?m,?mk) → rekomendasiMK(?m,?mk) | 5 |
| R11a | rencanaAmbil(?m,?mk) ∧ MataKuliahPilihan(?mk) ∧ ¬menempuh(?m,?mk) ∧ bolehAmbil(?m,?mk) ∧ targetProfesi(?m,?p) ∧ kompetensiInti(?p,?k) ∧ kurangKompetensi(?m,?k) ∧ mengajarkan(?mk,?k) → sangatSesuai(?m,?mk) | 6 |
| R11b | … ∧ kompetensiPendukung(?p,?k) ∧ kurangKompetensi(?m,?k) ∧ mengajarkan(?mk,?k) ∧ ¬sangatSesuai(?m,?mk) → cukupSesuai(?m,?mk) | 7 |
| R11c | … ∧ targetProfesi(?m,?p) ∧ ¬sangatSesuai(?m,?mk) ∧ ¬cukupSesuai(?m,?mk) → kurangSesuai(?m,?mk) | 8 |

## Rencana mata kuliah pilihan (R11, CQ9)

Mahasiswa dapat menyebut mata kuliah pilihan yang ingin diambil (fakta masukan `rencanaAmbil`), lalu sistem menilainya terhadap target profesi: **sangat sesuai** (menutup kompetensi inti yang masih kurang), **cukup sesuai** (hanya pendukung), atau **kurang sesuai** (tidak menutup kesenjangan). Untuk rencana yang kurang sesuai, sistem menyebut profesi yang justru dibantu mata kuliah itu dan alternatif dari R10. Rencana yang prasyaratnya belum terpenuhi dilaporkan "belum boleh" (R5-R8), bukan dinilai.

- Ini saran, bukan larangan. Minat, jadwal, kuota kelas, dan batas SKS tidak dimodelkan; bobot kompetensi belum dikalibrasi. Pada semester awal hasilnya berupa arah, bukan vonis.
- Rencana contoh ada di `kb/rencana_contoh.py` (8 mahasiswa, 16 rencana) dan di `cypher/career_advisor_neo4j_aturan.cypher` (relasi `RENCANA_AMBIL`); ubah keduanya bersamaan.
- Streamlit: pilih rencana pada panel kiri, hasil di tab "Rencana pilihan (CQ9)". Query Cypher: CQ9a dan CQ9b di `cypher/career_advisor_neo4j_query.cypher`.
- Hasil yang diharapkan di Neo4j: SANGAT_SESUAI 4, CUKUP_SESUAI 4, KURANG_SESUAI 7 (total relasi turunan 6.759).

## Data knowledge base

Bersumber dari Module Handbook S1 Teknik Informatika ITS (Kurikulum 2023–2028) dan halaman laboratorium departemen.

- 89 mata kuliah: 44 wajib (semester 1–8) dan 45 pilihan, lengkap dengan kode resmi, SKS, semester, dan prasyarat.
- 8 RMK resmi: RPL, KBJ, KCV, AJK, GIGA, AP, MCI, PKT.
- 60 kompetensi, 26 profesi (dikelompokkan per rumpun terdekat), 32 mahasiswa contoh (24 TI, 4 RPL, 4 RKA).
- Cakupan: S1 Teknik Informatika, dengan mahasiswa contoh dari prodi RPL dan RKA (prasyarat per prodi).

## Batasan dan hal yang belum terverifikasi

- Pengelompokan mata kuliah pilihan ke RMK tidak tercantum di handbook; mengikuti daftar mata kuliah pada halaman tiap laboratorium dan materi pengenalan dosen departemen. Satu mata kuliah hanya ditempatkan pada satu RMK walau ada yang tercantum di dua lab.
- Prasyarat TI sudah dicocokkan dengan halaman SIAKAD (Kurikulum 2023, diakses 7 Des 2026); prasyarat RPL/RKA dari dokumen kurikulum prodi masing-masing.
- 9 mata kuliah "Topik Khusus" dan Magang belum dimodelkan karena isinya tidak tetap.
- Batas lulus 56 (nilai C) sesuai Peraturan Akademik ITS; ambang prasyarat sistem (C) sengaja lebih ketat dari aturan resmi (D).
- Bobot kompetensi inti (2) dan pendukung (1) belum dikalibrasi dengan snapshot lowongan kerja.
- Ground truth diturunkan dari KB yang sama (menguji konsistensi implementasi, bukan kebenaran isi KB).

## Prasyarat per program studi

Prasyarat tidak lagi satu untuk semua. `kb/data.py` menyimpan prasyarat S1 Teknik Informatika di `MATA_KULIAH` (disamakan dengan SIAKAD, Kurikulum 2023) dan prasyarat RPL/RKA di `PRASYARAT_PRODI`. Untuk mata kuliah yang ada di kurikulum prodi (lewat padanan di `kb/mahasiswa_tambahan.py`), prasyarat prodi menggantikan prasyarat TI; daftar kosong berarti tanpa prasyarat. Mata kuliah di luar kurikulum prodi memakai prasyarat TI. Mesin memilih prasyarat sesuai prodi mahasiswa (R5-R7).

- Prasyarat yang merujuk mata kuliah tanpa padanan (mis. Analisis dan Perancangan Sistem Informasi di RPL) tidak dimodelkan.
- Ambang prasyarat sistem tetap nilai C (>= 56), lebih ketat dari aturan resmi (minimal D).
- Setelah mengubah `kb/data.py`, jalankan `python kb/build_ontology.py` agar `career_advisor.owl` ikut diperbarui.
- Cypher: relasi `PRASYARAT` punya atribut `prodi`. Jalankan `cypher/career_advisor_neo4j.cypher`, lalu `cypher/career_advisor_neo4j_aturan.cypher` (inferensi dihitung di Neo4j; file inferensi statis lama sudah dibuang).
