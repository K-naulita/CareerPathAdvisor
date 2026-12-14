// =============================================================================
// Career Path Advisor Informatika ITS - Aturan inferensi R1-R11 dalam Cypher
// JALANKAN SETELAH career_advisor_neo4j.cypher (butuh graph dasar).
// Prasyarat dibaca per program studi: relasi PRASYARAT punya atribut prodi (TI, RPL, RKA) dan hanya
// yang prodinya sama dengan mahasiswa yang dipakai R5-R7.
// File inferensi statis lama (career_advisor_neo4j_inferensi.cypher) sudah dibuang: jangan dipakai.
//
// Setiap aturan di advisor/engine.py ditulis ulang sebagai satu statement Cypher dan
// dijalankan per tahap, sama seperti eksekusi bertingkat di rule engine Python:
//   tahap 1: R1, R2, R3, R4   (positif)
//   tahap 2: R5, R6, R9       (negasi atas hasil tahap 1)
//   tahap 3: R7               (negasi atas hasil tahap 1-2)
//   tahap 4: R8
//   tahap 5: R10
//   tahap 6: R11a  (sangat sesuai)  |  tahap 7: R11b (cukup sesuai)  |  tahap 8: R11c (kurang sesuai)
//   R11 menilai rencana mengambil mata kuliah pilihan (relasi masukan RENCANA_AMBIL) terhadap target profesi.
// Negasi (¬) memakai predikat pola NOT (a)-[:REL]->(b), setara negation as failure.
// Hasil berupa relasi turunan bertanda turunan: true dan atribut aturan (aturan penurunnya).
// Statement memakai MERGE, jadi aman dijalankan ulang tanpa menggandakan relasi.
//
// Cara membaca hasil: statement terakhir menghitung relasi turunan per jenis.
// Nilai yang diharapkan (sama dengan rule engine Python dan reasoner Pellet untuk R1-R4):
//   MENEMPUH 1010, ADA_DATA_NILAI 1006, LULUS 1002, MEMILIKI_KOMPETENSI 754,
//   BELUM_BOLEH_AMBIL 334, TIDAK_DIKETAHUI 4, BOLEH_AMBIL 2670,
//   KURANG_KOMPETENSI 96, REKOMENDASI_MK 60,
//   SANGAT_SESUAI 3, CUKUP_SESUAI 4, KURANG_SESUAI 7   (R11, dari 16 rencana contoh di bawah; Text Mining D12 wajib di RKA)
//   Total relasi turunan: 6950 (6936 dari R1-R10 + 14 dari R11).
//   Revisi Desember 2026: 5 mata kuliah khas RPL/RKA ikut penalaran, dan mata kuliah yang wajib di prodi
//   mahasiswa (atribut wajibProdi) tidak dihitung sebagai MataKuliahPilihan pada R10 dan R11.
// =============================================================================

// ---------------------------------------------------------------- Persiapan
// Buang relasi turunan lama (mis. dari file inferensi statis) agar hasil dihitung dari nol.
MATCH ()-[r]->() WHERE r.turunan = true DELETE r;

// ---------------------------------------------------------------- Masukan rencana (fakta dasar, bukan turunan)
// rencanaAmbil(?m,?mk): mata kuliah pilihan yang direncanakan mahasiswa. Daftar yang sama dengan
// kb/rencana_contoh.py. Relasi ini TIDAK bertanda turunan, jadi tidak ikut terhapus oleh pembersihan di atas.
// Ubah atau tambah pasangan pada daftar untuk mencoba rencana lain.
UNWIND [
  ['M11', 'MK_KomputasiAwan'],
  ['M11', 'MK_Animasi3D'],
  ['M12', 'MK_PemrogramanAntarmuka'],
  ['M12', 'MK_GameEngine'],
  ['M13', 'MK_PemrogramanKompetitif'],
  ['M13', 'MK_KomputasiKuantum'],
  ['D01', 'MK_TextMining'],
  ['D01', 'MK_GameEdukasi'],
  ['D03', 'MK_DesainUX'],
  ['D03', 'MK_BigData'],
  ['D12', 'MK_TextMining'],
  ['D12', 'MK_GameEngine'],
  ['M03', 'MK_KeamananJaringan'],
  ['M03', 'MK_Animasi3D'],
  ['M04', 'MK_BigData'],
  ['M04', 'MK_Animasi3D']
] AS p
MATCH (m:Mahasiswa {id: p[0]}), (mk:MataKuliahPilihan {id: p[1]})
MERGE (m)-[:RENCANA_AMBIL]->(mk);

// ---------------------------------------------------------------- Tahap 1
// R1: Pengambilan(?e) ∧ olehMahasiswa(?e,?m) ∧ padaMataKuliah(?e,?mk) → menempuh(?m,?mk)
MATCH (e:Pengambilan)-[:OLEH_MAHASISWA]->(m:Mahasiswa), (e)-[:PADA_MATA_KULIAH]->(mk:MataKuliah)
MERGE (m)-[r:MENEMPUH]->(mk)
SET r.turunan = true, r.aturan = 'R1';

// R2: ... ∧ nilaiAkhir(?e,?n) → adaDataNilai(?m,?mk)
MATCH (e:Pengambilan)-[:OLEH_MAHASISWA]->(m:Mahasiswa), (e)-[:PADA_MATA_KULIAH]->(mk:MataKuliah)
WHERE e.nilaiAkhir IS NOT NULL
MERGE (m)-[r:ADA_DATA_NILAI]->(mk)
SET r.turunan = true, r.aturan = 'R2';

// R3: ... ∧ nilaiAkhir(?e,?n) ∧ ?n ≥ batasLulus → lulus(?m,?mk)   (batas lulus 56, BATAS_LULUS di kb/data.py)
WITH 56.0 AS batasLulus
MATCH (e:Pengambilan)-[:OLEH_MAHASISWA]->(m:Mahasiswa), (e)-[:PADA_MATA_KULIAH]->(mk:MataKuliah)
WHERE e.nilaiAkhir >= batasLulus
MERGE (m)-[r:LULUS]->(mk)
SET r.turunan = true, r.aturan = 'R3';

// R4: lulus(?m,?mk) ∧ mengajarkan(?mk,?k) → memilikiKompetensi(?m,?k)
MATCH (m:Mahasiswa)-[:LULUS]->(mk:MataKuliah)-[:MENGAJARKAN]->(k:Kompetensi)
MERGE (m)-[r:MEMILIKI_KOMPETENSI]->(k)
SET r.turunan = true, r.aturan = 'R4';

// ---------------------------------------------------------------- Tahap 2
// R5: Mahasiswa(?m) ∧ prodi(?m,?d) ∧ prasyarat(?y,?z,?d) ∧ ¬menempuh(?m,?z) → belumBolehAmbil(?m,?y)
MATCH (m:Mahasiswa), (y:MataKuliah)-[pr:PRASYARAT]->(z:MataKuliah)
WHERE pr.prodi = m.prodi AND NOT (m)-[:MENEMPUH]->(z)
MERGE (m)-[r:BELUM_BOLEH_AMBIL]->(y)
SET r.turunan = true,
    r.aturan = CASE WHEN r.aturan IS NULL THEN 'R5' WHEN r.aturan CONTAINS 'R5' THEN r.aturan ELSE r.aturan + ',R5' END;

// R6: Mahasiswa(?m) ∧ prodi(?m,?d) ∧ prasyarat(?y,?z,?d) ∧ adaDataNilai(?m,?z) ∧ ¬lulus(?m,?z) → belumBolehAmbil(?m,?y)
MATCH (m:Mahasiswa), (y:MataKuliah)-[pr:PRASYARAT]->(z:MataKuliah)
WHERE pr.prodi = m.prodi AND (m)-[:ADA_DATA_NILAI]->(z) AND NOT (m)-[:LULUS]->(z)
MERGE (m)-[r:BELUM_BOLEH_AMBIL]->(y)
SET r.turunan = true,
    r.aturan = CASE WHEN r.aturan IS NULL THEN 'R6' WHEN r.aturan CONTAINS 'R6' THEN r.aturan ELSE r.aturan + ',R6' END;

// R9: Mahasiswa(?m) ∧ targetProfesi(?m,?p) ∧ membutuhkan(?p,?k) ∧ ¬memilikiKompetensi(?m,?k) → kurangKompetensi(?m,?k)
//     (membutuhkan = KOMPETENSI_INTI atau KOMPETENSI_PENDUKUNG)
MATCH (m:Mahasiswa)-[:TARGET_PROFESI]->(p:Profesi)-[:KOMPETENSI_INTI|KOMPETENSI_PENDUKUNG]->(k:Kompetensi)
WHERE NOT (m)-[:MEMILIKI_KOMPETENSI]->(k)
MERGE (m)-[r:KURANG_KOMPETENSI]->(k)
SET r.turunan = true, r.aturan = 'R9';

// ---------------------------------------------------------------- Tahap 3
// R7: Mahasiswa(?m) ∧ prodi(?m,?d) ∧ prasyarat(?y,?z,?d) ∧ menempuh(?m,?z) ∧ ¬adaDataNilai(?m,?z) ∧ ¬belumBolehAmbil(?m,?y) → tidakDiketahui(?m,?y)
MATCH (m:Mahasiswa), (y:MataKuliah)-[pr:PRASYARAT]->(z:MataKuliah)
WHERE pr.prodi = m.prodi AND (m)-[:MENEMPUH]->(z) AND NOT (m)-[:ADA_DATA_NILAI]->(z) AND NOT (m)-[:BELUM_BOLEH_AMBIL]->(y)
MERGE (m)-[r:TIDAK_DIKETAHUI]->(y)
SET r.turunan = true, r.aturan = 'R7';

// ---------------------------------------------------------------- Tahap 4
// R8: Mahasiswa(?m) ∧ MataKuliah(?y) ∧ ¬belumBolehAmbil(?m,?y) ∧ ¬tidakDiketahui(?m,?y) → bolehAmbil(?m,?y)
MATCH (m:Mahasiswa), (y:MataKuliah)
WHERE NOT (m)-[:BELUM_BOLEH_AMBIL]->(y) AND NOT (m)-[:TIDAK_DIKETAHUI]->(y)
MERGE (m)-[r:BOLEH_AMBIL]->(y)
SET r.turunan = true, r.aturan = 'R8';

// ---------------------------------------------------------------- Tahap 5
// R10: kurangKompetensi(?m,?k) ∧ mengajarkan(?mk,?k) ∧ MataKuliahPilihan(?mk) ∧ ¬menempuh(?m,?mk) ∧ bolehAmbil(?m,?mk) → rekomendasiMK(?m,?mk)
//      MataKuliahPilihan dibaca per prodi: mata kuliah yang wajib di prodi mahasiswa (mk.wajibProdi) tidak termasuk.
MATCH (m:Mahasiswa)-[:KURANG_KOMPETENSI]->(k:Kompetensi), (mk:MataKuliahPilihan)-[:MENGAJARKAN]->(k)
WHERE NOT (m)-[:MENEMPUH]->(mk) AND (m)-[:BOLEH_AMBIL]->(mk)
  AND NOT m.prodi IN coalesce(mk.wajibProdi, [])
MERGE (m)-[r:REKOMENDASI_MK]->(mk)
SET r.turunan = true, r.aturan = 'R10';

// ---------------------------------------------------------------- Tahap 6-8 (R11)
// R11a: rencanaAmbil(?m,?mk) ∧ MataKuliahPilihan(?mk) ∧ ¬menempuh(?m,?mk) ∧ bolehAmbil(?m,?mk) ∧ targetProfesi(?m,?p)
//       ∧ kompetensiInti(?p,?k) ∧ kurangKompetensi(?m,?k) ∧ mengajarkan(?mk,?k) → sangatSesuai(?m,?mk)
MATCH (m:Mahasiswa)-[:RENCANA_AMBIL]->(mk:MataKuliahPilihan),
      (m)-[:TARGET_PROFESI]->(:Profesi)-[:KOMPETENSI_INTI]->(k:Kompetensi),
      (m)-[:KURANG_KOMPETENSI]->(k), (mk)-[:MENGAJARKAN]->(k)
WHERE NOT (m)-[:MENEMPUH]->(mk) AND (m)-[:BOLEH_AMBIL]->(mk)
  AND NOT m.prodi IN coalesce(mk.wajibProdi, [])
MERGE (m)-[r:SANGAT_SESUAI]->(mk)
SET r.turunan = true, r.aturan = 'R11a';

// R11b: ... ∧ kompetensiPendukung(?p,?k) ∧ kurangKompetensi(?m,?k) ∧ mengajarkan(?mk,?k) ∧ ¬sangatSesuai(?m,?mk) → cukupSesuai(?m,?mk)
MATCH (m:Mahasiswa)-[:RENCANA_AMBIL]->(mk:MataKuliahPilihan),
      (m)-[:TARGET_PROFESI]->(:Profesi)-[:KOMPETENSI_PENDUKUNG]->(k:Kompetensi),
      (m)-[:KURANG_KOMPETENSI]->(k), (mk)-[:MENGAJARKAN]->(k)
WHERE NOT (m)-[:MENEMPUH]->(mk) AND (m)-[:BOLEH_AMBIL]->(mk) AND NOT (m)-[:SANGAT_SESUAI]->(mk)
  AND NOT m.prodi IN coalesce(mk.wajibProdi, [])
MERGE (m)-[r:CUKUP_SESUAI]->(mk)
SET r.turunan = true, r.aturan = 'R11b';

// R11c: rencanaAmbil(?m,?mk) ∧ MataKuliahPilihan(?mk) ∧ ¬menempuh(?m,?mk) ∧ bolehAmbil(?m,?mk) ∧ targetProfesi(?m,?p)
//       ∧ ¬sangatSesuai(?m,?mk) ∧ ¬cukupSesuai(?m,?mk) → kurangSesuai(?m,?mk)
MATCH (m:Mahasiswa)-[:RENCANA_AMBIL]->(mk:MataKuliahPilihan), (m)-[:TARGET_PROFESI]->(:Profesi)
WHERE NOT (m)-[:MENEMPUH]->(mk) AND (m)-[:BOLEH_AMBIL]->(mk)
  AND NOT (m)-[:SANGAT_SESUAI]->(mk) AND NOT (m)-[:CUKUP_SESUAI]->(mk)
  AND NOT m.prodi IN coalesce(mk.wajibProdi, [])
MERGE (m)-[r:KURANG_SESUAI]->(mk)
SET r.turunan = true, r.aturan = 'R11c';

// ---------------------------------------------------------------- Pemeriksaan hasil
MATCH ()-[r]->() WHERE r.turunan = true RETURN type(r) AS relasi, count(*) AS jumlah ORDER BY relasi;
