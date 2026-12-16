"""
15 mahasiswa dummy tambahan dari tiga program studi di Departemen Teknik Informatika ITS:
S1 Teknik Informatika (TI), S1 Rekayasa Perangkat Lunak (RPL), dan
S1 Rekayasa Kecerdasan Artifisial (RKA).

Kondisi data: per Semester Gasal 2026/2027. Riwayat berisi mata kuliah dari semester
yang SUDAH selesai (semester berjalan belum dinilai). Semester genap pada data ini
menandakan mahasiswa yang pernah cuti akademik satu semester; semester 9 menandakan
mahasiswa yang melewati masa studi normal.

Riwayat disusun dari kurikulum asli tiap prodi:
- TI : Module Handbook Bachelor of Informatics Program ITS (Kurikulum 2023-2028)
- RPL: Dokumen Kurikulum Program Studi S1 Rekayasa Perangkat Lunak ITS 2023, Tabel 8.1-8.8
- RKA: Dokumen Kurikulum 2023-2028 Prodi Sarjana Rekayasa Kecerdasan Artifisial (Revisi 1), Tabel 8.1-8.8

Knowledge base memodelkan kurikulum TI, sehingga setiap mata kuliah RPL/RKA diberi
padanan (kesetaraan) ke mata kuliah TI di knowledge base. Mata kuliah tanpa padanan
(mis. Metode Formal, Kecerdasan Komputasional) tetap dicatat di riwayat asli tetapi
tidak ikut dalam penalaran. Semua nama dan nilai fiktif.
"""

# ------------------------------------------------------------------ kurikulum per prodi
# (semester, kode, nama, sks, [padanan id knowledge base])
KURIKULUM = {
    "TI": [  # kode sama dengan knowledge base; padanan = dirinya sendiri (diisi otomatis)
    ],
    "RPL": [
        (1, "SM234101", "Kalkulus 1", 3, ["MK_Kalkulus1"]),
        (1, "ER234102", "Dasar Pemrograman", 3, ["MK_DasarPemrograman"]),
        (1, "ER234103", "Sistem Digital dan Organisasi Komputer", 3, ["MK_SistemDigital", "MK_OrganisasiKomputer"]),
        (1, "ER234105", "Aljabar Linier", 3, ["MK_AljabarLinier"]),
        (1, "ER234104", "Sistem Basis Data", 4, ["MK_SistemBasisData"]),
        (1, "ER234101", "Pengembangan Perangkat Lunak", 3, ["MK_KPPL"]),
        (2, "ER234202", "Pemrograman Berorientasi Obyek", 3, ["MK_PBO"]),
        (2, "ER234203", "Struktur Data", 3, ["MK_StrukturData"]),
        (2, "ER234205", "Matematika Diskrit", 3, ["MK_MatematikaDiskrit"]),
        (2, "ER234201", "Rekayasa Kebutuhan", 3, ["MK_RekayasaKebutuhan"]),
        (2, "ER234204", "Komputasi Numerik", 3, ["MK_KomputasiNumerik"]),
        (2, "EE234101", "Pengenalan Teknologi Elektro dan Informatika Cerdas", 2, ["MK_PTEIC"]),
        (3, "ER234302", "Pemrograman Web", 3, ["MK_PemrogramanWeb"]),
        (3, "ER234301", "Sistem Operasi dan Jaringan Komputer", 3, ["MK_SistemOperasi", "MK_JaringanKomputer"]),
        (3, "ER234307", "Perancangan Perangkat Lunak", 3, ["MK_PPL"]),
        (3, "ER234306", "Teori Graf", 3, ["MK_TeoriGraf"]),
        (3, "ER234305", "Perancangan dan Analisis Algoritma", 3, ["MK_PAA"]),
        (3, "ER234303", "Konsep Kecerdasan Artifisial", 3, ["MK_KonsepKA"]),
        (3, "ER234305b", "Pemrograman Perangkat Bergerak", 3, ["MK_PPB"]),  # kode di dokumen sama dengan PAA
        (4, "ER234406", "Interaksi Manusia dan Komputer", 3, ["MK_IMK"]),
        (4, "ER234405", "Probabilistik dan Statistik", 3, ["MK_ProbStat"]),
        (4, "ER234404", "Otomata", 3, ["MK_Otomata"]),
        (4, "ER234401", "Analisis dan Perancangan Sistem Informasi", 3, []),
        (4, "ER234402", "Konstruksi Perangkat Lunak", 3, ["MK_KonstruksiPL"]),
        (4, "ER234403", "Arsitektur Perangkat Lunak", 3, ["MK_ArsitekturPL"]),
        (4, "ER234407", "Pemrograman Berbasis Kerangka Kerja", 3, ["MK_PBKK"]),
        (5, "ER234501", "Metode Formal", 3, []),
        (5, "ER234502", "Pengujian Perangkat Lunak", 3, []),
        (5, "ER234503", "Kualitas Perangkat Lunak", 3, ["MK_KualitasPL"]),
        (5, "ER234504", "Manajemen Proyek Perangkat Lunak", 3, ["MK_ManajemenProyekPL"]),
        (5, "ER234505", "Evolusi Perangkat Lunak", 3, ["MK_EvolusiPL"]),
        (6, "UG234914", "Bahasa Inggris", 2, ["MK_BahasaInggris"]),
        (6, "UG234915", "Teknopreneur", 2, ["MK_Technopreneurship"]),
        (6, "UG23490X", "Agama", 2, ["MK_Agama"]),
        (6, "UG234913", "Kewarganegaraan", 2, ["MK_Kewarganegaraan"]),
        (6, "ER234601", "Proyek Perangkat Lunak", 4, ["MK_Capstone"]),
        (6, "ER234602", "Kerja Praktek", 5, ["MK_KerjaPraktik"]),
        (7, "ER234702", "Pra Tugas Akhir", 3, ["MK_ProposalTA"]),
        (7, "UG234912", "Bahasa Indonesia", 2, ["MK_BahasaIndonesia"]),
        (7, "UG234911", "Pancasila", 2, ["MK_Pancasila"]),
        (7, "UG234916", "Aplikasi Teknologi dan Transformasi Digital", 3, ["MK_ATTD"]),
        (7, "ER234701", "Etika Profesi", 2, ["MK_EtikaProfesi"]),
        (8, "ER234801", "Tugas Akhir", 4, ["MK_TugasAkhir"]),
    ],
    "RKA": [
        (1, "SM234101", "Kalkulus 1", 3, ["MK_Kalkulus1"]),
        (1, "EW234101", "Pengenalan Teknologi Elektro dan Informatika Cerdas", 2, ["MK_PTEIC"]),
        (1, "EA234101", "Aljabar Linier", 3, ["MK_AljabarLinier"]),
        (1, "EA234102", "Dasar Pemrograman", 3, ["MK_DasarPemrograman"]),
        (1, "EA234103", "Matematika Diskrit", 2, ["MK_MatematikaDiskrit"]),
        (1, "EA234104", "Sistem Operasi", 3, ["MK_SistemOperasi"]),
        (1, "EA234105", "Basis Data", 3, ["MK_SistemBasisData"]),
        (2, "SM234201", "Kalkulus 2", 3, ["MK_Kalkulus2"]),
        (2, "EA234201", "Probabilitas dan Statistik", 3, ["MK_ProbStat"]),
        (2, "EA234202", "Konsep Kecerdasan Artifisial", 3, ["MK_KonsepKA"]),
        (2, "EA234203", "Struktur Data", 3, ["MK_StrukturData"]),
        (2, "EA234204", "Jaringan Komputer", 3, ["MK_JaringanKomputer"]),
        (2, "EA234205", "Teori Graf", 2, ["MK_TeoriGraf"]),
        (3, "EA234301", "Keamanan Informasi", 3, ["MK_KeamananInformasi"]),
        (3, "EA234302", "Perancangan dan Analisis Algoritma", 3, ["MK_PAA"]),
        (3, "EA234303", "Pemrograman Berorientasi Objek", 3, ["MK_PBO"]),
        (3, "EA234304", "Pembelajaran Mesin", 4, ["MK_PembelajaranMesin"]),
        (3, "EA234305", "Kecerdasan Komputasional", 4, []),
        (3, "EA234306", "Penambangan Data", 4, ["MK_DataMining"]),
        (4, "EA234401", "Konsep Pengembangan dan Perancangan Perangkat Lunak", 3, ["MK_KPPL", "MK_PPL"]),
        (4, "EA234402", "Grafika Komputer", 3, ["MK_GrafikaKomputer"]),
        (4, "EA234403", "Interaksi Manusia dan Komputer", 3, ["MK_IMK"]),
        (4, "EA234404", "Pemrograman Web", 3, ["MK_PemrogramanWeb"]),
        (4, "EA234405", "Deep Learning", 3, ["MK_DeepLearning"]),
        (4, "EA234406", "Pengolahan Citra Digital", 3, ["MK_PCVK"]),
        (4, "EA234501", "Pemrosesan Bahasa Natural", 3, ["MK_TextMining"]),  # padanan terdekat
        (5, "EA234502", "Pemodelan 3D", 3, ["MK_Animasi3D"]),
        (5, "EA234503", "Visi Komputer", 3, ["MK_PCVK"]),
        (5, "EA234504", "Gim Cerdas", 3, ["MK_GameCerdas"]),
        (5, "EA234505", "Realitas X", 3, ["MK_RealitasX"]),
        (5, "EA234506", "Visualisasi Informasi", 3, []),
        (6, "UG234914", "Bahasa Inggris", 2, ["MK_BahasaInggris"]),
        (6, "UG234915", "Kewirausahaan Berbasis Teknologi", 2, ["MK_Technopreneurship"]),
        (6, "UG2349XX", "Agama", 2, ["MK_Agama"]),
        (6, "UG234913", "Kewarganegaraan", 2, ["MK_Kewarganegaraan"]),
        (6, "EA234601", "Capstone Project", 4, ["MK_Capstone"]),
        (6, "EA234701", "Etika Profesi", 2, ["MK_EtikaProfesi"]),
        (7, "EA234602", "Kerja Praktik", 4, ["MK_KerjaPraktik"]),
        (7, "UG234912", "Bahasa Indonesia", 2, ["MK_BahasaIndonesia"]),
        (7, "UG234911", "Pancasila", 2, ["MK_Pancasila"]),
        (7, "UG234916", "Aplikasi Teknologi dan Transformasi Digital", 3, ["MK_ATTD"]),
        (7, "EA234702", "Proposal Tugas Akhir", 3, ["MK_ProposalTA"]),
        (8, "EA234801", "Tugas Akhir", 5, ["MK_TugasAkhir"]),
    ],
}

# ------------------------------------------------------------------ 15 mahasiswa
# level = kemampuan rata-rata (nilai dasar); nilai tiap mata kuliah divariasikan secara
# deterministik di sekitar level. "ubah" menimpa nilai: angka, None (nilai belum diinput).
# "pilihan" = mata kuliah pilihan (id knowledge base) yang sudah ditempuh.
# "ulang" = pengambilan pertama yang gagal sebelum diulang: {kode: nilai gagal}.
# Mata kuliah khas RPL/RKA yang tidak punya padanan di kurikulum TI (revisi Desember 2026).
# Dimodelkan sebagai mata kuliah wajib khas prodi beserta kompetensinya (sumber S7/S8),
# sehingga ikut menurunkan kompetensi mahasiswa RPL dan RKA.
# kode -> (id KB, nama, semester, prodi, [kompetensi])
KHAS_PRODI = {
    "ER234401": ("MK_APSI", "Analisis dan Perancangan Sistem Informasi", 4, "RPL", ["K_RekayasaKebutuhan", "K_SistemEnterprise"]),
    "ER234501": ("MK_MetodeFormal", "Metode Formal", 5, "RPL", ["K_TeoriKomputasi"]),
    "ER234502": ("MK_PengujianPL", "Pengujian Perangkat Lunak", 5, "RPL", ["K_PengujianPL"]),
    "EA234305": ("MK_KecerdasanKomputasional", "Kecerdasan Komputasional", 3, "RKA", ["K_KecerdasanArtifisial", "K_RisetOperasi"]),
    "EA234506": ("MK_VisualisasiInformasi", "Visualisasi Informasi", 5, "RKA", ["K_AnalisisDataLanjut"]),
}
KHAS_IDS = {v[0] for v in KHAS_PRODI.values()}
for _p in ("RPL", "RKA"):
    KURIKULUM[_p] = [(s, k, n, sks, [KHAS_PRODI[k][0]] if (not pad and k in KHAS_PRODI) else pad)
                     for s, k, n, sks, pad in KURIKULUM[_p]]

MAHASISWA = {
    # ---------------- Teknik Informatika
    "D01": dict(nama="Aulia Rahma", prodi="TI", angkatan=2025, semester=3, target="P_DataScientist", level=86,
                keterangan="Mahasiswa baru berprestasi; baru menyelesaikan 2 semester"),
    "D02": dict(nama="Bima Prasetyo", prodi="TI", angkatan=2024, semester=4, target="P_BackendEngineer", level=70,
                ulang={"SM234201": 48}, ubah={"SM234201": 63},
                keterangan="Pernah cuti 1 semester; mengulang Kalkulus 2"),
    "D03": dict(nama="Clara Anindya", prodi="TI", angkatan=2024, semester=5, target="P_UIUXDesigner", level=80,
                ubah={"EF234403": 50},
                keterangan="Otomata tidak lulus (tidak menjadi prasyarat mata kuliah lain)"),
    "D04": dict(nama="Dewa Mahendra", prodi="TI", angkatan=2023, semester=6, target="P_CloudEngineer", level=76,
                pilihan={"MK_SistemTerdistribusi": 81, "MK_TeknologiAntarJaringan": 74},
                keterangan="Pernah cuti 1 semester; sudah mengambil 2 pilihan semester 5"),
    "D05": dict(nama="Elsa Wijaya", prodi="TI", angkatan=2023, semester=7, target="P_MLEngineer", level=88,
                pilihan={"MK_DataMining": 90, "MK_PCVK": 86}, ubah={"EF234603": None},
                keterangan="Nilai Kerja Praktik belum keluar"),
    "D06": dict(nama="Farhan Hakim", prodi="TI", angkatan=2022, semester=8, target="P_GameDeveloper", level=78,
                pilihan={"MK_TeknikPengembanganGame": 86, "MK_GameEngine": 88, "MK_Animasi3D": 84,
                         "MK_RealitasX": 80},
                keterangan="Pernah cuti 1 semester; fokus rumpun GIGA"),
    "D07": dict(nama="Gilang Saputra", prodi="TI", angkatan=2022, semester=9, target="P_NetworkEngineer", level=68,
                pilihan={"MK_TeknologiAntarJaringan": 76, "MK_JaringanNirkabel": 72,
                         "MK_KeamananJaringan": 70, "MK_KomputasiPervasif": 71},
                ubah={"EF234801": 40},
                keterangan="Melewati masa studi normal; Tugas Akhir belum lulus"),
    # ---------------- Rekayasa Perangkat Lunak
    "D08": dict(nama="Hanif Ramadhan", prodi="RPL", angkatan=2025, semester=3, target="P_QAEngineer", level=79,
                keterangan="Mahasiswa RPL tahun kedua"),
    "D09": dict(nama="Intan Permata", prodi="RPL", angkatan=2024, semester=5, target="P_SystemAnalyst", level=83,
                keterangan="Analisis dan Perancangan SI tidak punya padanan di kurikulum TI"),
    "D10": dict(nama="Jordan Siregar", prodi="RPL", angkatan=2023, semester=7, target="P_BackendEngineer", level=81,
                pilihan={"MK_SistemTerdistribusi": 80, "MK_PemrogramanAntarmuka": 84, "MK_BasisDataTerdistribusi": 78},
                keterangan="Mengambil pilihan lintas rumpun (KBJ, MCI)"),
    "D11": dict(nama="Kezia Natalia", prodi="RPL", angkatan=2022, semester=8, target="P_ITProjectManager", level=84,
                pilihan={"MK_TataKelolaTI": 82, "MK_SistemEnterprise": 85, "MK_DesainUX": 80},
                keterangan="Pernah cuti 1 semester; minat manajemen proyek"),
    # ---------------- Rekayasa Kecerdasan Artifisial
    "D12": dict(nama="Lintang Ayu", prodi="RKA", angkatan=2025, semester=3, target="P_NLPEngineer", level=82,
                keterangan="Mahasiswa RKA tahun kedua"),
    "D13": dict(nama="Muhammad Rizky", prodi="RKA", angkatan=2024, semester=4, target="P_CVEngineer", level=74,
                ubah={"EA234304": None},
                keterangan="Pernah cuti 1 semester; nilai Pembelajaran Mesin belum diinput"),
    "D14": dict(nama="Nabila Putri", prodi="RKA", angkatan=2023, semester=6, target="P_DataScientist", level=87,
                pilihan={"MK_BigData": 85, "MK_TeknikPeramalan": 83},
                keterangan="Pernah cuti 1 semester; 2 pilihan semester 5"),
    "D15": dict(nama="Oktavian Fauzi", prodi="RKA", angkatan=2023, semester=7, target="P_XRDeveloper", level=77,
                ulang={"EA234402": 50}, ubah={"EA234402": 72},
                pilihan={"MK_DesainUX": 80, "MK_GameEngine": 78, "MK_AnalisisMultivariat": 74},
                keterangan="Mengulang Grafika Komputer; 3 pilihan semester 5-6"),
}


def _nilai(level, kode):
    """Nilai deterministik di sekitar level (rentang -8..+8), dibatasi 45..96."""
    off = (sum(ord(c) * (i + 1) for i, c in enumerate(kode)) % 17) - 8
    return max(45, min(96, level + off))


def riwayat_asli(sid, kode_ke_mk_ti):
    """Riwayat menurut kurikulum prodi masing-masing: daftar (sem, kode, nama, sks, nilai, [padanan])."""
    m = MAHASISWA[sid]
    kur = KURIKULUM[m["prodi"]] or [
        (sem, kode, nama, sks, [mid]) for mid, (kode, nama, sks, sem) in kode_ke_mk_ti.items()]
    out = []
    for sem, kode, nama, sks, padanan in sorted(kur):
        if sem >= m["semester"]:
            continue
        nilai = m.get("ubah", {}).get(kode, _nilai(m["level"], kode))
        out.append((sem, kode, nama, sks, nilai, padanan))
    return out


def ke_knowledge_base(mata_kuliah, kode_mk):
    """Mengubah 15 mahasiswa ke format MAHASISWA di kb/data.py (riwayat memakai id knowledge base)."""
    wajib_ti = {mid: (kode_mk[mid], v[0], v[1], v[2]) for mid, v in mata_kuliah.items()
                if v[3] == "wajib" and mid not in KHAS_IDS}
    hasil, ulang, info = {}, [], {}
    for sid, m in MAHASISWA.items():
        riwayat = {}
        for sem, kode, nama, sks, nilai, padanan in riwayat_asli(sid, wajib_ti):
            for mid in padanan:
                riwayat[mid] = nilai
        riwayat.update(m.get("pilihan", {}))
        hasil[sid] = (m["nama"], m["semester"], m["target"], riwayat, m["keterangan"])
        for kode, nilai in m.get("ulang", {}).items():
            kur = KURIKULUM[m["prodi"]] or [(0, kode_mk[mid], "", 0, [mid]) for mid in wajib_ti]
            for _s, k, _n, _sks, padanan in kur:
                if k == kode:
                    ulang += [(sid, mid, nilai) for mid in padanan]
        info[sid] = (m["prodi"], m["angkatan"])
    return hasil, ulang, info
