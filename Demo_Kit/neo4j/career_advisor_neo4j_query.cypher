// =============================================================================
// Career Path Advisor Informatika ITS - Query competency question CQ1-CQ9 (Cypher)
// JALANKAN SETELAH career_advisor_neo4j.cypher DAN career_advisor_neo4j_aturan.cypher (CQ9 butuh R11).
// Jalankan satu query per kali. Ubah nilai pada baris WITH (mahasiswa 'M02', mata kuliah
// 'MK_KeamananJaringan', profesi 'P_SecurityEngineer') untuk melihat kasus lain.
// Fungsi padanannya di advisor/queries.py ditulis di tiap judul.
// Hasil tiap query sudah dibandingkan dengan advisor/queries.py untuk seluruh 32 mahasiswa.
// =============================================================================

// ---- CQ1: Kompetensi yang dimiliki mahasiswa dan mata kuliah asalnya (R1-R4)
// padanan: cq1_kompetensi
WITH 'M01' AS mhs
MATCH (m:Mahasiswa {id: mhs})-[:MEMILIKI_KOMPETENSI]->(k:Kompetensi)
OPTIONAL MATCH (m)-[:LULUS]->(mk:MataKuliah)-[:MENGAJARKAN]->(k)
RETURN k.id AS kompetensi_id, k.nama AS kompetensi, collect(DISTINCT mk.id) AS dari_mata_kuliah
ORDER BY kompetensi_id;

// ---- CQ2: Kecocokan profesi: keseluruhan dan spesifik (kompetensi pembeda, tidak diberikan mata kuliah wajib di prodi mahasiswa). Bobot inti 2, pendukung 1
// padanan: cq2_kecocokan (SPARQL)
WITH 'M01' AS mhs
MATCH (m:Mahasiswa {id: mhs}), (p:Profesi)-[rel:KOMPETENSI_INTI|KOMPETENSI_PENDUKUNG]->(k:Kompetensi)
OPTIONAL MATCH (m)-[h:MEMILIKI_KOMPETENSI]->(k)
OPTIONAL MATCH (w:MataKuliah)-[:MENGAJARKAN]->(k) WHERE m.prodi IN coalesce(w.wajibProdi, [])
WITH p, k, CASE type(rel) WHEN 'KOMPETENSI_INTI' THEN 2 ELSE 1 END AS bobot,
     h IS NOT NULL AS punya, count(w) > 0 AS dasar
WITH p, sum(bobot) AS total,
     sum(CASE WHEN punya THEN bobot ELSE 0 END) AS dimiliki,
     sum(CASE WHEN NOT dasar THEN bobot ELSE 0 END) AS total_spesifik,
     sum(CASE WHEN NOT dasar AND punya THEN bobot ELSE 0 END) AS dimiliki_spesifik
WITH p, round(1000.0 * dimiliki / total) / 10 AS keseluruhan,
     CASE WHEN total_spesifik = 0 THEN null ELSE round(1000.0 * dimiliki_spesifik / total_spesifik) / 10 END AS spesifik
RETURN p.id AS profesi_id, p.nama AS profesi, spesifik, keseluruhan
ORDER BY coalesce(spesifik, keseluruhan) DESC, keseluruhan DESC, profesi;

// ---- CQ3: Kesenjangan kompetensi terhadap profesi target (R9); nilai_kosong = mata kuliah pengajar yang nilainya belum diinput
// padanan: cq3_kesenjangan
WITH 'M02' AS mhs
MATCH (m:Mahasiswa {id: mhs})-[:KURANG_KOMPETENSI]->(k:Kompetensi), (m)-[:TARGET_PROFESI]->(p:Profesi)-[rel:KOMPETENSI_INTI|KOMPETENSI_PENDUKUNG]->(k)
OPTIONAL MATCH (m)-[:MENEMPUH]->(mk:MataKuliah)-[:MENGAJARKAN]->(k)
WHERE NOT (m)-[:ADA_DATA_NILAI]->(mk)
WITH k, collect(DISTINCT type(rel)) AS tipe, collect(DISTINCT mk.id) AS nilai_kosong
RETURN k.id AS kompetensi_id, k.nama AS kompetensi,
       CASE WHEN 'KOMPETENSI_INTI' IN tipe THEN 'inti' ELSE 'pendukung' END AS jenis, nilai_kosong
ORDER BY jenis, kompetensi_id;

// ---- CQ4: Rekomendasi mata kuliah pilihan (R10), diurutkan menurut bobot kompetensi yang ditutup
// padanan: cq4_rekomendasi
WITH 'M02' AS mhs
MATCH (m:Mahasiswa {id: mhs})-[:TARGET_PROFESI]->(p:Profesi),
      (m)-[:REKOMENDASI_MK]->(mk:MataKuliahPilihan)-[:MENGAJARKAN]->(k:Kompetensi)<-[:KURANG_KOMPETENSI]-(m)
OPTIONAL MATCH (p)-[i:KOMPETENSI_INTI]->(k)
WITH mk, collect(DISTINCT k.id) AS menutup, sum(CASE WHEN i IS NULL THEN 1 ELSE 2 END) AS skor
OPTIONAL MATCH (mk)-[:BAGIAN_DARI_RMK]->(r:RMK)
RETURN mk.id AS mata_kuliah_id, mk.nama AS mata_kuliah, r.id AS rmk, mk.semester AS semester, menutup, skor
ORDER BY skor DESC, mk.semester, mk.id;

// ---- CQ5a: Kelayakan mengambil mata kuliah (R5-R8): boleh / tidak_terpenuhi / tidak_diketahui
// padanan: cq5_kelayakan
WITH 'M03' AS mhs, 'MK_KeamananJaringan' AS mkid
MATCH (m:Mahasiswa {id: mhs}), (y:MataKuliah {id: mkid})
OPTIONAL MATCH (m)-[b:BOLEH_AMBIL]->(y)
OPTIONAL MATCH (m)-[x:BELUM_BOLEH_AMBIL]->(y)
OPTIONAL MATCH (m)-[u:TIDAK_DIKETAHUI]->(y)
RETURN y.nama AS mata_kuliah,
       CASE WHEN b IS NOT NULL THEN 'boleh' WHEN x IS NOT NULL THEN 'tidak_terpenuhi' ELSE 'tidak_diketahui' END AS status,
       coalesce(x.aturan, u.aturan, b.aturan) AS aturan;

// ---- CQ5b: Alasan langsung: keadaan tiap prasyarat mata kuliah tersebut
// padanan: cq5_kelayakan
WITH 'M03' AS mhs, 'MK_KeamananJaringan' AS mkid
MATCH (m:Mahasiswa {id: mhs}), (y:MataKuliah {id: mkid})-[pr:PRASYARAT]->(z:MataKuliah)
WHERE pr.prodi = m.prodi
OPTIONAL MATCH (m)-[t:MENEMPUH]->(z)
OPTIONAL MATCH (m)-[n:ADA_DATA_NILAI]->(z)
OPTIONAL MATCH (m)-[l:LULUS]->(z)
RETURN z.id AS prasyarat_id, z.nama AS prasyarat,
       CASE WHEN t IS NULL THEN 'belum ditempuh (R5)'
            WHEN n IS NULL THEN 'ditempuh, nilai belum diinput (R7)'
            WHEN l IS NULL THEN 'ditempuh, tidak lulus (R6)'
            ELSE 'terpenuhi' END AS keadaan
ORDER BY prasyarat_id;

// ---- CQ5c: Akar penyebab: menelusuri rantai prasyarat yang terblokir hingga mata kuliah penyebab utama
// padanan: cq5_kelayakan
WITH 'M03' AS mhs, 'MK_KeamananJaringan' AS mkid
MATCH (m:Mahasiswa {id: mhs})-[:BELUM_BOLEH_AMBIL]->(b:MataKuliah)
WITH m, mkid, collect(b.id) AS terblokir
MATCH path = (y:MataKuliah {id: mkid})-[:PRASYARAT*1..]->(z:MataKuliah)
WHERE all(r IN relationships(path) WHERE r.prodi = m.prodi)
  AND all(n IN nodes(path)[0..size(nodes(path)) - 1] WHERE n.id IN terblokir)
  AND ( ((m)-[:ADA_DATA_NILAI]->(z) AND NOT (m)-[:LULUS]->(z))
     OR (NOT (m)-[:MENEMPUH]->(z) AND (m)-[:BOLEH_AMBIL]->(z)) )
OPTIONAL MATCH (m)-[t:MENEMPUH]->(z)
RETURN DISTINCT z.id AS akar_id, z.nama AS akar_penyebab,
       CASE WHEN t IS NOT NULL THEN 'tidak lulus, perlu diulang' ELSE 'belum ditempuh, sudah boleh diambil' END AS keterangan
ORDER BY akar_id;

// ---- CQ6: RMK paling relevan untuk sebuah profesi (jumlah kompetensi dan skor berbobot yang dicakup mata kuliah pilihan RMK)
// padanan: cq6_rmk (SPARQL)
WITH 'P_SecurityEngineer' AS pid
MATCH (p:Profesi {id: pid})-[rel:KOMPETENSI_INTI|KOMPETENSI_PENDUKUNG]->(k:Kompetensi)<-[:MENGAJARKAN]-(mk:MataKuliahPilihan)-[:BAGIAN_DARI_RMK]->(r:RMK)
WITH DISTINCT r, k, CASE type(rel) WHEN 'KOMPETENSI_INTI' THEN 2 ELSE 1 END AS bobot
RETURN r.id AS rmk, r.nama AS nama_rmk, sum(bobot) AS skor, count(k) AS jumlah_kompetensi
ORDER BY skor DESC, rmk;

// ---- CQ7: Penjelasan rekomendasi: aturan yang menurunkan, premis, dan sumber tiap fakta dasar
// padanan: cq7_jelaskan
WITH 'M02' AS mhs, 'MK_KeamananJaringan' AS mkid
MATCH (m:Mahasiswa {id: mhs})-[rek:REKOMENDASI_MK]->(mk:MataKuliah {id: mkid}),
      (m)-[kur:KURANG_KOMPETENSI]->(k:Kompetensi)<-[aj:MENGAJARKAN]-(mk),
      (m)-[:TARGET_PROFESI]->(p:Profesi)-[req:KOMPETENSI_INTI|KOMPETENSI_PENDUKUNG]->(k),
      (m)-[boleh:BOLEH_AMBIL]->(mk)
RETURN mk.nama AS rekomendasi, rek.aturan AS diturunkan_oleh,
       k.nama AS kompetensi_kurang, kur.aturan AS kesenjangan_oleh,
       p.nama AS profesi_target, type(req) AS jenis_kebutuhan, req.sumber AS sumber_kebutuhan,
       aj.sumber AS sumber_pengajaran, boleh.aturan AS kelayakan_oleh;

// ---- CQ8: Data belum tersedia: mata kuliah yang sudah ditempuh tetapi nilainya belum diinput
// padanan: cq8_data_kurang
WITH 'M04' AS mhs
MATCH (m:Mahasiswa {id: mhs})-[:MENEMPUH]->(mk:MataKuliah)
WHERE NOT (m)-[:ADA_DATA_NILAI]->(mk)
RETURN mk.id AS mata_kuliah_id, mk.nama AS mata_kuliah
ORDER BY mata_kuliah_id;

// ---- CQ9a: Penilaian rencana mengambil mata kuliah pilihan (R11): sangat_sesuai / cukup_sesuai / kurang_sesuai / belum_boleh
// padanan: cq9_evaluasi_rencana
WITH 'M12' AS mhs
MATCH (m:Mahasiswa {id: mhs})-[:RENCANA_AMBIL]->(mk:MataKuliahPilihan)
OPTIONAL MATCH (m)-[a:SANGAT_SESUAI]->(mk)
OPTIONAL MATCH (m)-[b:CUKUP_SESUAI]->(mk)
OPTIONAL MATCH (m)-[c:KURANG_SESUAI]->(mk)
OPTIONAL MATCH (m)-[x:BELUM_BOLEH_AMBIL]->(mk)
RETURN mk.id AS mata_kuliah_id, mk.nama AS mata_kuliah,
       CASE WHEN m.prodi IN coalesce(mk.wajibProdi, []) THEN 'wajib_prodi'
            WHEN a IS NOT NULL THEN 'sangat_sesuai' WHEN b IS NOT NULL THEN 'cukup_sesuai'
            WHEN c IS NOT NULL THEN 'kurang_sesuai' WHEN x IS NOT NULL THEN 'belum_boleh'
            ELSE 'tidak_diketahui' END AS penilaian,
       coalesce(a.aturan, b.aturan, c.aturan, x.aturan) AS aturan
ORDER BY mata_kuliah_id;

// ---- CQ9b: Untuk rencana yang kurang_sesuai: profesi yang justru dibantu mata kuliah itu (bobot inti 2, pendukung 1)
// padanan: cq9_evaluasi_rencana (profesi_dibantu)
WITH 'M12' AS mhs, 'MK_GameEngine' AS mkid
MATCH (m:Mahasiswa {id: mhs})-[:KURANG_SESUAI]->(mk:MataKuliahPilihan {id: mkid})-[:MENGAJARKAN]->(k:Kompetensi),
      (p:Profesi)-[rel:KOMPETENSI_INTI|KOMPETENSI_PENDUKUNG]->(k)
WHERE NOT (m)-[:TARGET_PROFESI]->(p)
WITH p, sum(CASE type(rel) WHEN 'KOMPETENSI_INTI' THEN 2 ELSE 1 END) AS bobot
RETURN p.id AS profesi_id, p.nama AS profesi, bobot
ORDER BY bobot DESC, profesi_id
LIMIT 3;
