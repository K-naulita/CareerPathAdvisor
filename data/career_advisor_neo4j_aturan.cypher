// =============================================================================
// Career Path Advisor Informatika ITS - Aturan inferensi R1-R10 dalam Cypher
// JALANKAN SETELAH career_advisor_neo4j.cypher (butuh graph dasar).
// Berkas ini MENGGANTIKAN career_advisor_neo4j_inferensi.cypher: jangan jalankan keduanya.
//
// Setiap aturan di advisor/engine.py ditulis ulang sebagai satu statement Cypher dan
// dijalankan per tahap, sama seperti eksekusi bertingkat di rule engine Python:
//   tahap 1: R1, R2, R3, R4   (positif)
//   tahap 2: R5, R6, R9       (negasi atas hasil tahap 1)
//   tahap 3: R7               (negasi atas hasil tahap 1-2)
//   tahap 4: R8
//   tahap 5: R10
// Negasi (¬) memakai predikat pola NOT (a)-[:REL]->(b), setara negation as failure.
// Hasil berupa relasi turunan bertanda turunan: true dan atribut aturan (aturan penurunnya).
// Statement memakai MERGE, jadi aman dijalankan ulang tanpa menggandakan relasi.
//
// Cara membaca hasil: statement terakhir menghitung relasi turunan per jenis.
// Nilai yang diharapkan (sama dengan rule engine Python dan reasoner Pellet untuk R1-R4):
//   MENEMPUH 998, ADA_DATA_NILAI 994, LULUS 990, MEMILIKI_KOMPETENSI 748,
//   BELUM_BOLEH_AMBIL 270, TIDAK_DIKETAHUI 10, BOLEH_AMBIL 2568,
//   KURANG_KOMPETENSI 98, REKOMENDASI_MK 70
// =============================================================================

// ---------------------------------------------------------------- Persiapan
// Buang relasi turunan lama (mis. dari file inferensi statis) agar hasil dihitung dari nol.
MATCH ()-[r]->() WHERE r.turunan = true DELETE r;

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
// R5: Mahasiswa(?m) ∧ prasyarat(?y,?z) ∧ ¬menempuh(?m,?z) → belumBolehAmbil(?m,?y)
MATCH (m:Mahasiswa), (y:MataKuliah)-[:PRASYARAT]->(z:MataKuliah)
WHERE NOT (m)-[:MENEMPUH]->(z)
MERGE (m)-[r:BELUM_BOLEH_AMBIL]->(y)
SET r.turunan = true,
    r.aturan = CASE WHEN r.aturan IS NULL THEN 'R5' WHEN r.aturan CONTAINS 'R5' THEN r.aturan ELSE r.aturan + ',R5' END;

// R6: Mahasiswa(?m) ∧ prasyarat(?y,?z) ∧ adaDataNilai(?m,?z) ∧ ¬lulus(?m,?z) → belumBolehAmbil(?m,?y)
MATCH (m:Mahasiswa), (y:MataKuliah)-[:PRASYARAT]->(z:MataKuliah)
WHERE (m)-[:ADA_DATA_NILAI]->(z) AND NOT (m)-[:LULUS]->(z)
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
// R7: Mahasiswa(?m) ∧ prasyarat(?y,?z) ∧ menempuh(?m,?z) ∧ ¬adaDataNilai(?m,?z) ∧ ¬belumBolehAmbil(?m,?y) → tidakDiketahui(?m,?y)
MATCH (m:Mahasiswa), (y:MataKuliah)-[:PRASYARAT]->(z:MataKuliah)
WHERE (m)-[:MENEMPUH]->(z) AND NOT (m)-[:ADA_DATA_NILAI]->(z) AND NOT (m)-[:BELUM_BOLEH_AMBIL]->(y)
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
MATCH (m:Mahasiswa)-[:KURANG_KOMPETENSI]->(k:Kompetensi), (mk:MataKuliahPilihan)-[:MENGAJARKAN]->(k)
WHERE NOT (m)-[:MENEMPUH]->(mk) AND (m)-[:BOLEH_AMBIL]->(mk)
MERGE (m)-[r:REKOMENDASI_MK]->(mk)
SET r.turunan = true, r.aturan = 'R10';

// ---------------------------------------------------------------- Pemeriksaan hasil
MATCH ()-[r]->() WHERE r.turunan = true RETURN type(r) AS relasi, count(*) AS jumlah ORDER BY relasi;
