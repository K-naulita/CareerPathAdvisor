"""
Sumber data knowledge base Career Path Advisor Informatika ITS.

File ini adalah hasil akuisisi pengetahuan (Bab III proposal) dalam bentuk
terstruktur. Ontologi OWL (career_advisor.owl) dibangkitkan dari file ini oleh
build_ontology.py, sehingga setiap fakta tetap punya atribut sumber.

Kode sumber (sesuai Tabel 3.1 proposal):
  S1 = Kurikulum S1 Teknik Informatika ITS 2023-2028, khususnya Module Handbook
       Bachelor of Informatics Program ITS (kode, nama, SKS, semester, prasyarat,
       isi mata kuliah)
  S2 = Halaman Laboratorium Departemen Teknik Informatika ITS (8 laboratorium/RMK)
  S3 = SFIA 9 (skills directory dan illustrative skills profiles)
  S4 = SKKNI Bidang Data Analitik (Kepmenaker 200/2021) dan
       SKKNI Bidang AI Subbidang Data Science (2020)
  S5 = Snapshot lowongan kerja entry-level (LinkedIn, JobStreet, Glints)
  S6 = Daftar Prasyarat Mata Kuliah SIAKAD S1 Teknik Informatika, Kurikulum 2023
  S7 = Dokumen Kurikulum Program Studi S1 Rekayasa Perangkat Lunak ITS 2023
  S8 = Dokumen Kurikulum 2023-2028 Prodi Sarjana Rekayasa Kecerdasan Artifisial (Revisi 1)

Cakupan: Program Studi S1 Teknik Informatika (reguler). Departemen Teknik
Informatika juga menaungi S1 Rekayasa Perangkat Lunak (kode ER) dan S1 Rekayasa
Kecerdasan Artifisial (kode EK); mata kuliah ber-kode ER/EK di bawah ini adalah
mata kuliah kedua prodi tersebut yang tercantum di kurikulum S1 Teknik Informatika.

CATATAN VERIFIKASI
- Kode, nama, SKS, dan semester diambil dari Module Handbook. Prasyarat S1 Teknik
  Informatika mengikuti halaman Daftar Prasyarat Mata Kuliah SIAKAD (Kurikulum 2023,
  diakses 7 Des 2026); syarat nilai di sana minimal D.
- Prasyarat RPL dan RKA berbeda dari TI dan disimpan terpisah di PRASYARAT_PRODI
  (Dokumen Kurikulum RPL 2023 dan RKA Revisi 1, Tabel 8.1-8.8).
- Pengelompokan mata kuliah pilihan ke RMK TIDAK tercantum di handbook; mengikuti daftar
  mata kuliah pada halaman tiap laboratorium dan materi pengenalan dosen departemen (S2).
  Satu mata kuliah hanya ditempatkan pada satu RMK walau ada yang tercantum di dua lab.
- Pemetaan mata kuliah -> kompetensi berasal dari isi mata kuliah di handbook.
- Bobot inti/pendukung profesi masih sementara (kalibrasi S5 pada pekan 15).
"""

SUMBER = {
    "S1": "Module Handbook Bachelor of Informatics Program ITS (Kurikulum S1 Teknik Informatika ITS 2023-2028)",
    "S2": "Halaman Laboratorium Departemen Teknik Informatika ITS",
    "S3": "SFIA 9 skills directory dan illustrative skills profiles",
    "S4": "SKKNI Bidang Data Analitik (Kepmenaker 200/2021) dan SKKNI AI Subbidang Data Science (2020)",
    "S5": "Snapshot lowongan kerja entry-level (LinkedIn, JobStreet, Glints)",
    "S6": "Daftar Prasyarat Mata Kuliah SIAKAD S1 Teknik Informatika, Kurikulum 2023 (diakses 7 Desember 2026)",
    "S7": "Dokumen Kurikulum Program Studi S1 Rekayasa Perangkat Lunak ITS 2023, Tabel 8.1-8.8",
    "S8": "Dokumen Kurikulum 2023-2028 Prodi Sarjana Rekayasa Kecerdasan Artifisial (Revisi 1), Tabel 8.1-8.8",
    "INPUT": "Data riwayat studi yang dimasukkan pengguna (mahasiswa contoh/dummy)",
}

# Batas lulus (nilai angka). 56 = nilai C (asumsi; verifikasi dengan Peraturan
# Akademik ITS). Dipakai oleh R3.
BATAS_LULUS = 56.0

# Ambang prasyarat sistem (R6) memakai batas lulus C; Peraturan Akademik: minimal D (>= 41).
# ---------------------------------------------------------------- RMK (8 lab resmi)
RMK = {
    "RPL": "Rekayasa Perangkat Lunak",
    "KBJ": "Komputasi Berbasis Jaringan",
    "KCV": "Komputasi Cerdas dan Visi",
    "AJK": "Teknologi Jaringan dan Keamanan Siber Cerdas (NETICS)",
    "GIGA": "Grafika, Interaksi, Gim dan Analitik",
    "AP": "Algoritma dan Pemrograman",
    "MCI": "Manajemen Cerdas Informasi",
    "PKT": "Pemodelan dan Komputasi Terapan",
}

# ---------------------------------------------------------- Kompetensi
KOMPETENSI = {
    # dasar & matematika
    "K_Kalkulus": "Kalkulus",
    "K_AljabarLinier": "Aljabar linier",
    "K_MatematikaDiskrit": "Matematika diskrit dan teori graf",
    "K_TeoriKomputasi": "Teori komputasi dan otomata",
    "K_Statistika": "Probabilitas dan statistika",
    "K_KomputasiNumerik": "Komputasi numerik",
    "K_ArsitekturKomputer": "Sistem digital dan organisasi komputer",
    # pemrograman & algoritma
    "K_PemrogramanDasar": "Pemrograman dasar",
    "K_StrukturData": "Struktur data",
    "K_OOP": "Pemrograman berorientasi objek",
    "K_AnalisisAlgoritma": "Perancangan dan analisis algoritma",
    "K_AlgoritmaLanjut": "Pemecahan masalah algoritmik lanjut",
    "K_PengolahanSinyal": "Pemrograman pengolahan sinyal",
    "K_KomputasiKuantum": "Komputasi kuantum",
    # rekayasa perangkat lunak
    "K_ProsesPL": "Proses dan siklus pengembangan perangkat lunak",
    "K_DesainPL": "Perancangan perangkat lunak dan design pattern",
    "K_RekayasaKebutuhan": "Rekayasa kebutuhan",
    "K_ManajemenProyekPL": "Manajemen proyek perangkat lunak",
    "K_PengujianPL": "Pengujian dan penjaminan kualitas perangkat lunak",
    "K_ArsitekturPL": "Arsitektur dan evolusi perangkat lunak",
    "K_PengembanganWeb": "Pengembangan web",
    "K_Framework": "Pemrograman berbasis kerangka kerja (MVC)",
    "K_PengembanganMobile": "Pengembangan aplikasi perangkat bergerak",
    "K_API": "Pemrograman antarmuka (API, integrasi layanan)",
    # data & kecerdasan
    "K_BasisData": "Desain dan query basis data",
    "K_AdministrasiBasisData": "Manajemen dan administrasi basis data",
    "K_KecerdasanArtifisial": "Kecerdasan artifisial",
    "K_MachineLearning": "Machine learning",
    "K_DeepLearning": "Deep learning",
    "K_DataMining": "Data mining",
    "K_VisiKomputer": "Pengolahan citra dan visi komputer",
    "K_NLP": "Text mining dan pemrosesan bahasa",
    "K_Robotika": "Robotika",
    "K_RekayasaPengetahuan": "Rekayasa pengetahuan",
    "K_BigData": "Big data",
    "K_AnalisisDataLanjut": "Analisis data multivariat dan sains data terapan",
    "K_Peramalan": "Teknik peramalan",
    # sistem informasi
    "K_SistemEnterprise": "Sistem enterprise dan proses bisnis",
    "K_TataKelolaTI": "Tata kelola dan audit teknologi informasi",
    "K_SIG": "Sistem informasi geografis",
    # jaringan, sistem, keamanan
    "K_SistemOperasi": "Sistem operasi",
    "K_JaringanKomputer": "Jaringan komputer",
    "K_PemrogramanJaringan": "Pemrograman jaringan",
    "K_RoutingInfrastruktur": "Routing dan infrastruktur antar jaringan",
    "K_JaringanNirkabel": "Jaringan nirkabel dan komputasi bergerak",
    "K_SistemTerdistribusi": "Sistem terdistribusi",
    "K_KomputasiAwan": "Komputasi awan",
    "K_IoT": "Internet of Things dan jaringan sensor",
    "K_KeamananInformasi": "Keamanan informasi dan kriptografi",
    "K_KeamananJaringan": "Keamanan jaringan",
    "K_KeamananAplikasi": "Keamanan aplikasi",
    "K_ForensikDigital": "Forensik digital",
    # grafika, interaksi, game
    "K_GrafikaKomputer": "Grafika komputer",
    "K_Animasi3D": "Animasi komputer dan pemodelan 3D",
    "K_PengembanganGame": "Pengembangan game",
    "K_XR": "Realitas virtual, augmented, dan mixed (XR)",
    "K_IMK": "Interaksi manusia dan komputer",
    "K_UXDesign": "Desain pengalaman pengguna (UX)",
    # pemodelan & komputasi terapan
    "K_PemodelanSimulasi": "Pemodelan dan simulasi",
    "K_RisetOperasi": "Riset operasi dan optimasi",
}

# ---------------------------------------------------------- Mata kuliah
# id: (nama, sks, semester, jenis, rmk|None, [prasyarat], [kompetensi])
# Kode resmi ada di KODE_MK.
MATA_KULIAH = {
    # ================= WAJIB (semester 1-8)
    "MK_Kalkulus1": ("Kalkulus 1", 3, 1, "wajib", None, [], ["K_Kalkulus"]),
    "MK_DasarPemrograman": ("Dasar Pemrograman", 4, 1, "wajib", None, [], ["K_PemrogramanDasar"]),
    "MK_SistemDigital": ("Sistem Digital", 3, 1, "wajib", None, [], ["K_ArsitekturKomputer"]),
    "MK_AljabarLinier": ("Aljabar Linier", 3, 1, "wajib", None, [], ["K_AljabarLinier"]),
    "MK_SistemBasisData": ("Sistem Basis Data", 4, 1, "wajib", None, [], ["K_BasisData"]),

    "MK_StrukturData": ("Struktur Data", 4, 2, "wajib", None, ["MK_DasarPemrograman"], ["K_StrukturData"]),
    "MK_SistemOperasi": ("Sistem Operasi", 4, 2, "wajib", None, ["MK_SistemDigital"], ["K_SistemOperasi"]),
    "MK_OrganisasiKomputer": ("Organisasi Komputer", 3, 2, "wajib", None, ["MK_SistemDigital"], ["K_ArsitekturKomputer"]),
    "MK_KomputasiNumerik": ("Komputasi Numerik", 3, 2, "wajib", None, ["MK_AljabarLinier"], ["K_KomputasiNumerik"]),
    "MK_Kalkulus2": ("Kalkulus 2", 3, 2, "wajib", None, ["MK_Kalkulus1"], ["K_Kalkulus"]),
    "MK_PTEIC": ("Pengenalan Teknologi Elektro dan Informatika Cerdas", 2, 2, "wajib", None, [], []),

    "MK_PemrogramanWeb": ("Pemrograman Web", 3, 3, "wajib", None, ["MK_SistemBasisData"], ["K_PengembanganWeb"]),
    "MK_PBO": ("Pemrograman Berorientasi Obyek", 3, 3, "wajib", None, ["MK_StrukturData"], ["K_OOP"]),
    "MK_JaringanKomputer": ("Jaringan Komputer", 4, 3, "wajib", None, ["MK_SistemOperasi"], ["K_JaringanKomputer"]),
    "MK_TeoriGraf": ("Teori Graf", 3, 3, "wajib", None, ["MK_Kalkulus2"], ["K_MatematikaDiskrit"]),
    "MK_MatematikaDiskrit": ("Matematika Diskrit", 3, 3, "wajib", None, ["MK_Kalkulus2"], ["K_MatematikaDiskrit"]),
    "MK_KonsepKA": ("Konsep Kecerdasan Artifisial", 3, 3, "wajib", None, ["MK_StrukturData"], ["K_KecerdasanArtifisial"]),
    "MK_KPPL": ("Konsep Pengembangan Perangkat Lunak", 2, 3, "wajib", None, [], ["K_ProsesPL"]),

    "MK_PemrogramanJaringan": ("Pemrograman Jaringan", 3, 4, "wajib", None, ["MK_JaringanKomputer"], ["K_PemrogramanJaringan"]),
    "MK_ProbStat": ("Probabilitas dan Statistik", 3, 4, "wajib", None, ["MK_MatematikaDiskrit"], ["K_Statistika"]),
    "MK_Otomata": ("Otomata", 2, 4, "wajib", None, ["MK_Kalkulus2"], ["K_TeoriKomputasi"]),
    "MK_ManajemenBasisData": ("Manajemen Basis Data", 3, 4, "wajib", None, ["MK_SistemBasisData"], ["K_AdministrasiBasisData"]),
    "MK_PAA": ("Perancangan dan Analisis Algoritma", 3, 4, "wajib", None, ["MK_StrukturData"], ["K_AnalisisAlgoritma"]),
    "MK_PembelajaranMesin": ("Pembelajaran Mesin", 3, 4, "wajib", None, ["MK_KonsepKA"], ["K_MachineLearning"]),
    "MK_PPL": ("Perancangan Perangkat Lunak", 3, 4, "wajib", None, ["MK_KPPL"], ["K_DesainPL"]),

    "MK_PBKK": ("Pemrograman Berbasis Kerangka Kerja", 3, 5, "wajib", None, ["MK_PBO"], ["K_Framework", "K_PengembanganWeb"]),
    "MK_KeamananInformasi": ("Keamanan Informasi", 3, 5, "wajib", None, ["MK_JaringanKomputer"], ["K_KeamananInformasi"]),
    "MK_PemodelanSimulasi": ("Pemodelan dan Simulasi", 3, 5, "wajib", None, ["MK_ProbStat"], ["K_PemodelanSimulasi"]),
    "MK_GrafikaKomputer": ("Grafika Komputer", 3, 5, "wajib", None, ["MK_PBO"], ["K_GrafikaKomputer"]),
    "MK_RSBP": ("Rekayasa Sistem Berbasis Pengetahuan", 3, 5, "wajib", None, ["MK_ManajemenBasisData"], ["K_RekayasaPengetahuan"]),

    "MK_BahasaInggris": ("Bahasa Inggris", 2, 6, "wajib", None, [], []),
    "MK_Technopreneurship": ("Technopreneurship", 2, 6, "wajib", None, [], []),
    "MK_Agama": ("Agama", 2, 6, "wajib", None, [], []),
    "MK_Kewarganegaraan": ("Kewarganegaraan", 2, 6, "wajib", None, [], []),
    "MK_PPB": ("Pemrograman Perangkat Bergerak", 3, 6, "wajib", None, ["MK_PBO"], ["K_PengembanganMobile"]),
    "MK_IMK": ("Interaksi Manusia dan Komputer", 3, 6, "wajib", None, ["MK_PBO"], ["K_IMK"]),
    "MK_Capstone": ("Capstone Project", 3, 6, "wajib", None, [], ["K_ProsesPL"]),
    "MK_KerjaPraktik": ("Kerja Praktik", 4, 6, "wajib", None, [], []),

    "MK_BahasaIndonesia": ("Bahasa Indonesia", 2, 7, "wajib", None, [], []),
    "MK_Pancasila": ("Pancasila", 2, 7, "wajib", None, [], []),
    "MK_ATTD": ("Aplikasi Teknologi dan Transformasi Digital", 3, 7, "wajib", None, [], []),
    "MK_EtikaProfesi": ("Etika Profesi", 2, 7, "wajib", None, [], []),
    "MK_ProposalTA": ("Proposal Tugas Akhir", 2, 7, "wajib", None, [], []),
    "MK_TugasAkhir": ("Tugas Akhir", 5, 8, "wajib", None, [], []),

    # ================= PILIHAN per RMK
    # --- RPL
    "MK_RekayasaKebutuhan": ("Rekayasa Kebutuhan", 3, 5, "pilihan", "RPL", [], ["K_RekayasaKebutuhan"]),
    "MK_ManajemenProyekPL": ("Manajemen Proyek Perangkat Lunak", 3, 5, "pilihan", "RPL", [], ["K_ManajemenProyekPL"]),
    "MK_PemrogramanAntarmuka": ("Pemrograman Berbasis Antarmuka", 3, 6, "pilihan", "AP", ["MK_PemrogramanWeb"], ["K_API"]),
    "MK_KualitasPL": ("Kualitas Perangkat Lunak", 3, 6, "pilihan", "RPL", ["MK_PPL"], ["K_PengujianPL"]),
    "MK_KonstruksiPL": ("Konstruksi Perangkat Lunak", 3, 6, "pilihan", "RPL", ["MK_PPL"], ["K_PengujianPL", "K_OOP"]),
    "MK_ArsitekturPL": ("Arsitektur Perangkat Lunak", 3, 7, "pilihan", "RPL", ["MK_PPL"], ["K_ArsitekturPL"]),
    "MK_EvolusiPL": ("Evolusi Perangkat Lunak", 3, 7, "pilihan", "RPL", ["MK_PPL"], ["K_ArsitekturPL"]),
    # --- KCV
    "MK_PCVK": ("Pengolahan Citra dan Visi Komputer", 3, 5, "pilihan", "KCV", ["MK_PembelajaranMesin"], ["K_VisiKomputer"]),
    "MK_DataMining": ("Data Mining", 3, 5, "pilihan", "KCV", ["MK_PembelajaranMesin"], ["K_DataMining"]),
    "MK_DeepLearning": ("Deep Learning", 3, 6, "pilihan", "KCV", ["MK_PembelajaranMesin"], ["K_DeepLearning"]),
    "MK_TextMining": ("Text Mining", 3, 6, "pilihan", "KCV", [], ["K_NLP"]),
    "MK_Robotika": ("Robotika", 3, 6, "pilihan", "KCV", [], ["K_Robotika"]),
    # --- MCI
    "MK_SistemEnterprise": ("Sistem Enterprise", 3, 5, "pilihan", "MCI", ["MK_ManajemenBasisData"], ["K_SistemEnterprise"]),
    "MK_TataKelolaTI": ("Tata Kelola Teknologi Informasi", 3, 5, "pilihan", "MCI", ["MK_ManajemenBasisData"], ["K_TataKelolaTI"]),
    "MK_AuditSistem": ("Audit Sistem", 3, 6, "pilihan", "MCI", ["MK_ManajemenBasisData"], ["K_TataKelolaTI"]),
    "MK_BasisDataTerdistribusi": ("Basis Data Terdistribusi", 3, 6, "pilihan", "MCI", ["MK_ManajemenBasisData"], ["K_SistemTerdistribusi", "K_AdministrasiBasisData"]),
    "MK_SIG": ("Sistem Informasi Geografis", 3, 6, "pilihan", "MCI", [], ["K_SIG"]),
    "MK_BigData": ("Big Data", 3, 7, "pilihan", "MCI", ["MK_ManajemenBasisData"], ["K_BigData"]),
    # --- AJK
    "MK_TeknologiAntarJaringan": ("Teknologi Antar Jaringan", 3, 5, "pilihan", "AJK", ["MK_JaringanKomputer"], ["K_RoutingInfrastruktur"]),
    "MK_JaringanNirkabel": ("Jaringan Nirkabel", 3, 5, "pilihan", "AJK", ["MK_JaringanKomputer"], ["K_JaringanNirkabel"]),
    "MK_KeamananJaringan": ("Keamanan Jaringan", 3, 6, "pilihan", "AJK", ["MK_JaringanKomputer"], ["K_KeamananJaringan"]),
    "MK_KeamananAplikasi": ("Keamanan Aplikasi", 3, 6, "pilihan", "AJK", ["MK_OrganisasiKomputer", "MK_SistemOperasi"], ["K_KeamananAplikasi"]),
    "MK_ForensikDigital": ("Forensik Digital", 3, 7, "pilihan", "KBJ", ["MK_PemrogramanJaringan"], ["K_ForensikDigital"]),
    # --- KBJ
    "MK_SistemTerdistribusi": ("Sistem Terdistribusi", 3, 5, "pilihan", "KBJ", [], ["K_SistemTerdistribusi"]),
    "MK_KomputasiBergerak": ("Komputasi Bergerak", 3, 6, "pilihan", "KBJ", ["MK_JaringanKomputer"], ["K_JaringanNirkabel"]),
    "MK_KomputasiPervasif": ("Komputasi Pervasif dan Jaringan Sensor", 3, 6, "pilihan", "KBJ", ["MK_JaringanKomputer"], ["K_IoT"]),
    "MK_TeknologiIoT": ("Teknologi IoT", 3, 7, "pilihan", "AJK", [], ["K_IoT"]),
    "MK_KomputasiAwan": ("Komputasi Awan", 3, 7, "pilihan", "KBJ", [], ["K_KomputasiAwan"]),
    # --- GIGA
    "MK_TeknikPengembanganGame": ("Teknik Pengembangan Game", 3, 5, "pilihan", "GIGA", [], ["K_PengembanganGame"]),
    "MK_Animasi3D": ("Animasi Komputer dan Pemodelan 3D", 3, 6, "pilihan", "GIGA", [], ["K_Animasi3D"]),
    "MK_GameEdukasi": ("Game Edukasi dan Simulasi", 3, 6, "pilihan", "GIGA", [], ["K_PengembanganGame"]),
    "MK_DesainUX": ("Desain Pengalaman Pengguna", 3, 6, "pilihan", "GIGA", [], ["K_UXDesign"]),
    "MK_GameEngine": ("Game Engine", 3, 6, "pilihan", "GIGA", [], ["K_PengembanganGame"]),
    "MK_GameCerdas": ("Game Cerdas", 3, 7, "pilihan", "GIGA", [], ["K_PengembanganGame", "K_KecerdasanArtifisial"]),
    "MK_RealitasX": ("Realitas X", 3, 7, "pilihan", "GIGA", ["MK_GrafikaKomputer"], ["K_XR"]),
    # --- AP
    "MK_PemrogramanKompetitif": ("Pemrograman Kompetitif", 3, 5, "pilihan", "AP", [], ["K_AlgoritmaLanjut"]),
    "MK_PengolahanSinyal": ("Pemrograman Pengolahan Sinyal", 3, 7, "pilihan", "AP", ["MK_PAA"], ["K_PengolahanSinyal"]),
    "MK_KomputasiKuantum": ("Komputasi Kuantum", 3, 7, "pilihan", "MCI", [], ["K_KomputasiKuantum"]),
    # --- PKT
    "MK_RisetOperasi": ("Riset Operasi", 3, 5, "pilihan", "PKT", [], ["K_RisetOperasi"]),
    "MK_SimulasiSistemDinamik": ("Simulasi Sistem Dinamik", 3, 6, "pilihan", "PKT", ["MK_PemodelanSimulasi"], ["K_PemodelanSimulasi"]),
    "MK_SimulasiBerbasisAgen": ("Simulasi Berbasis Agen", 3, 6, "pilihan", "PKT", ["MK_PemodelanSimulasi"], ["K_PemodelanSimulasi"]),
    "MK_TeknikPeramalan": ("Teknik Peramalan", 3, 6, "pilihan", "PKT", [], ["K_Peramalan"]),
    "MK_PemrogramanSainsData": ("Pemrograman Sains Data Terapan", 3, 7, "pilihan", "AP", [], ["K_AnalisisDataLanjut"]),
    "MK_AnalisisMultivariat": ("Analisis Data Multivariat", 3, 7, "pilihan", "PKT", ["MK_ProbStat"], ["K_AnalisisDataLanjut"]),
    "MK_SimulasiBerorientasiObjek": ("Simulasi Berorientasi Obyek", 3, 7, "pilihan", "PKT", ["MK_PemodelanSimulasi"], ["K_PemodelanSimulasi"]),
}

KODE_MK = {
    "MK_Kalkulus1": "SM234101", "MK_DasarPemrograman": "EF234101", "MK_SistemDigital": "EF234102",
    "MK_AljabarLinier": "EF234103", "MK_SistemBasisData": "EF234104",
    "MK_StrukturData": "EF234201", "MK_SistemOperasi": "EF234202", "MK_OrganisasiKomputer": "EF234203",
    "MK_KomputasiNumerik": "EF234204", "MK_Kalkulus2": "SM234201", "MK_PTEIC": "EW234201",
    "MK_PemrogramanWeb": "EF234301", "MK_PBO": "EF234302", "MK_JaringanKomputer": "EF234303",
    "MK_TeoriGraf": "EF234304", "MK_MatematikaDiskrit": "EF234305", "MK_KonsepKA": "EK234201", "MK_KPPL": "EF234307",
    "MK_PemrogramanJaringan": "EF234401", "MK_ProbStat": "EF234402", "MK_Otomata": "EF234403",
    "MK_ManajemenBasisData": "EF234404", "MK_PAA": "EF234405", "MK_PembelajaranMesin": "EF234406", "MK_PPL": "ER234301",
    "MK_PBKK": "EF234501", "MK_KeamananInformasi": "EF234502", "MK_PemodelanSimulasi": "EF234503",
    "MK_GrafikaKomputer": "EF234504", "MK_RSBP": "EF234505",
    "MK_BahasaInggris": "UG234914", "MK_Technopreneurship": "UG234915", "MK_Agama": "UG23490X",
    "MK_Kewarganegaraan": "UG234913", "MK_PPB": "EF234601", "MK_IMK": "EF234602", "MK_Capstone": "EF234622",
    "MK_KerjaPraktik": "EF234603",
    "MK_BahasaIndonesia": "UG234912", "MK_Pancasila": "UG234911", "MK_ATTD": "UG234916",
    "MK_EtikaProfesi": "EF234701", "MK_ProposalTA": "EF234702", "MK_TugasAkhir": "EF234801",
    "MK_RekayasaKebutuhan": "ER234201", "MK_ManajemenProyekPL": "ER234504", "MK_PemrogramanAntarmuka": "EF234608",
    "MK_KualitasPL": "ER234503", "MK_KonstruksiPL": "ER234402", "MK_ArsitekturPL": "ER234403", "MK_EvolusiPL": "ER234505",
    "MK_PCVK": "EF234517", "MK_DataMining": "EF234518", "MK_DeepLearning": "EF234619", "MK_TextMining": "EK234501",
    "MK_Robotika": "EK234601",
    "MK_SistemEnterprise": "EF234513", "MK_TataKelolaTI": "EF234514", "MK_AuditSistem": "EF234615",
    "MK_BasisDataTerdistribusi": "EF234616", "MK_SIG": "EF234617", "MK_BigData": "EF234712",
    "MK_TeknologiAntarJaringan": "EF234506", "MK_JaringanNirkabel": "EF234507", "MK_KeamananJaringan": "EF234606",
    "MK_KeamananAplikasi": "EF234607", "MK_ForensikDigital": "EF234705",
    "MK_SistemTerdistribusi": "EF234508", "MK_KomputasiBergerak": "EF234604", "MK_KomputasiPervasif": "EF234605",
    "MK_TeknologiIoT": "EF234703", "MK_KomputasiAwan": "EF234704",
    "MK_TeknikPengembanganGame": "EF234511", "MK_Animasi3D": "EF234612", "MK_GameEdukasi": "EF234613",
    "MK_DesainUX": "EF234614", "MK_GameEngine": "EF234618", "MK_GameCerdas": "EF234710", "MK_RealitasX": "EF234711",
    "MK_PemrogramanKompetitif": "EF234509", "MK_PengolahanSinyal": "EF234706", "MK_KomputasiKuantum": "EF234713",
    "MK_RisetOperasi": "EF234510", "MK_SimulasiSistemDinamik": "EF234609", "MK_SimulasiBerbasisAgen": "EF234610",
    "MK_TeknikPeramalan": "EF234611", "MK_PemrogramanSainsData": "EF234707", "MK_AnalisisMultivariat": "EF234708",
    "MK_SimulasiBerorientasiObjek": "EF234709",
}

# ---------------------------------------------------------- Profesi
# id: (nama, sumber, [kompetensi inti], [kompetensi pendukung])
PROFESI = {
    # ---- rumpun RPL
    "P_BackendEngineer": ("Backend Software Engineer", "S3",
        ["K_OOP", "K_BasisData", "K_API", "K_Framework"],
        ["K_SistemTerdistribusi", "K_KomputasiAwan", "K_PengujianPL", "K_AnalisisAlgoritma"]),
    "P_FrontendDeveloper": ("Frontend Web Developer", "S3",
        ["K_PengembanganWeb", "K_Framework", "K_UXDesign"],
        ["K_IMK", "K_API", "K_PengujianPL"]),
    "P_MobileDeveloper": ("Mobile App Developer", "S3",
        ["K_PengembanganMobile", "K_OOP", "K_API"],
        ["K_UXDesign", "K_JaringanNirkabel", "K_PengujianPL"]),
    "P_QAEngineer": ("Software QA Engineer", "S3",
        ["K_PengujianPL", "K_RekayasaKebutuhan", "K_ProsesPL"],
        ["K_KeamananAplikasi", "K_ArsitekturPL", "K_PengembanganWeb"]),
    "P_SystemAnalyst": ("System Analyst", "S3",
        ["K_RekayasaKebutuhan", "K_DesainPL", "K_SistemEnterprise"],
        ["K_ManajemenProyekPL", "K_BasisData", "K_UXDesign"]),
    "P_ITProjectManager": ("IT Project Manager", "S3",
        ["K_ManajemenProyekPL", "K_RekayasaKebutuhan", "K_ProsesPL"],
        ["K_TataKelolaTI", "K_UXDesign"]),
    # ---- rumpun KCV
    "P_DataScientist": ("Data Scientist", "S3; S4",
        ["K_Statistika", "K_MachineLearning", "K_DataMining", "K_PemrogramanDasar"],
        ["K_DeepLearning", "K_AnalisisDataLanjut", "K_BigData", "K_NLP"]),
    "P_MLEngineer": ("Machine Learning Engineer", "S3; S4",
        ["K_MachineLearning", "K_DeepLearning", "K_AljabarLinier", "K_OOP"],
        ["K_KomputasiAwan", "K_BigData", "K_API"]),
    "P_CVEngineer": ("Computer Vision Engineer", "S3; S4",
        ["K_VisiKomputer", "K_DeepLearning", "K_AljabarLinier"],
        ["K_PengolahanSinyal", "K_Robotika", "K_MachineLearning"]),
    "P_NLPEngineer": ("NLP Engineer", "S3; S4",
        ["K_NLP", "K_MachineLearning", "K_DeepLearning"],
        ["K_DataMining", "K_Statistika", "K_BigData"]),
    # ---- rumpun MCI
    "P_DataAnalyst": ("Data / BI Analyst", "S3; S4",
        ["K_Statistika", "K_BasisData", "K_AnalisisDataLanjut"],
        ["K_DataMining", "K_SistemEnterprise", "K_Peramalan"]),
    "P_DataEngineer": ("Data Engineer", "S3; S4",
        ["K_BigData", "K_BasisData", "K_SistemTerdistribusi", "K_AdministrasiBasisData"],
        ["K_KomputasiAwan", "K_PemrogramanDasar", "K_DataMining"]),
    "P_DBA": ("Database Administrator", "S3",
        ["K_AdministrasiBasisData", "K_BasisData", "K_SistemOperasi"],
        ["K_SistemTerdistribusi", "K_KeamananInformasi", "K_KomputasiAwan"]),
    "P_ITAuditor": ("IT Governance and Audit Specialist", "S3",
        ["K_TataKelolaTI", "K_SistemEnterprise", "K_KeamananInformasi"],
        ["K_AdministrasiBasisData", "K_ManajemenProyekPL"]),
    "P_GISAnalyst": ("GIS Analyst", "S3",
        ["K_SIG", "K_BasisData", "K_AnalisisDataLanjut"],
        ["K_PemrogramanDasar", "K_PengembanganWeb"]),
    # ---- rumpun AJK
    "P_NetworkEngineer": ("Network Engineer", "S3",
        ["K_JaringanKomputer", "K_RoutingInfrastruktur", "K_JaringanNirkabel", "K_SistemOperasi"],
        ["K_KeamananJaringan", "K_PemrogramanJaringan", "K_IoT"]),
    "P_SecurityEngineer": ("Cyber Security Engineer", "S3",
        ["K_KeamananInformasi", "K_KeamananJaringan", "K_KeamananAplikasi", "K_JaringanKomputer"],
        ["K_ForensikDigital", "K_SistemOperasi", "K_ArsitekturKomputer"]),
    "P_ForensicAnalyst": ("Digital Forensic Analyst", "S3",
        ["K_ForensikDigital", "K_KeamananInformasi", "K_PemrogramanJaringan"],
        ["K_KeamananJaringan", "K_SistemOperasi", "K_BasisData"]),
    # ---- rumpun KBJ
    "P_CloudEngineer": ("Cloud / DevOps Engineer", "S3",
        ["K_KomputasiAwan", "K_SistemTerdistribusi", "K_SistemOperasi", "K_JaringanKomputer"],
        ["K_ProsesPL", "K_KeamananAplikasi", "K_API"]),
    "P_IoTEngineer": ("IoT Engineer", "S3",
        ["K_IoT", "K_JaringanNirkabel", "K_ArsitekturKomputer"],
        ["K_PemrogramanJaringan", "K_KomputasiAwan", "K_PengolahanSinyal"]),
    # ---- rumpun GIGA
    "P_GameDeveloper": ("Game Developer", "S3",
        ["K_PengembanganGame", "K_GrafikaKomputer", "K_OOP"],
        ["K_Animasi3D", "K_KecerdasanArtifisial", "K_AljabarLinier"]),
    "P_UIUXDesigner": ("UI/UX Designer", "S3",
        ["K_UXDesign", "K_IMK"],
        ["K_PengembanganWeb", "K_RekayasaKebutuhan"]),
    "P_XRDeveloper": ("AR/VR (XR) Developer", "S3",
        ["K_XR", "K_GrafikaKomputer", "K_Animasi3D"],
        ["K_PengembanganGame", "K_IMK", "K_AljabarLinier"]),
    # ---- rumpun AP
    "P_AlgorithmEngineer": ("Algorithm Engineer", "S3",
        ["K_AlgoritmaLanjut", "K_AnalisisAlgoritma", "K_StrukturData", "K_MatematikaDiskrit"],
        ["K_PengolahanSinyal", "K_KomputasiKuantum", "K_TeoriKomputasi"]),
    # ---- rumpun PKT
    "P_OptimizationAnalyst": ("Simulation and Optimization Analyst", "S3",
        ["K_RisetOperasi", "K_PemodelanSimulasi", "K_Statistika"],
        ["K_Peramalan", "K_KomputasiNumerik", "K_AnalisisDataLanjut"]),
    "P_ForecastingAnalyst": ("Quantitative / Forecasting Analyst", "S3",
        ["K_Peramalan", "K_Statistika", "K_AnalisisDataLanjut"],
        ["K_MachineLearning", "K_KomputasiNumerik"]),
}

# Rumpun yang paling dekat dengan tiap profesi (untuk tampilan; tidak dipakai aturan)
PROFESI_RMK = {
    "P_BackendEngineer": "RPL", "P_FrontendDeveloper": "RPL", "P_MobileDeveloper": "RPL",
    "P_QAEngineer": "RPL", "P_SystemAnalyst": "RPL", "P_ITProjectManager": "RPL",
    "P_DataScientist": "KCV", "P_MLEngineer": "KCV", "P_CVEngineer": "KCV", "P_NLPEngineer": "KCV",
    "P_DataAnalyst": "MCI", "P_DataEngineer": "MCI", "P_DBA": "MCI", "P_ITAuditor": "MCI", "P_GISAnalyst": "MCI",
    "P_NetworkEngineer": "AJK", "P_SecurityEngineer": "AJK", "P_ForensicAnalyst": "AJK",
    "P_CloudEngineer": "KBJ", "P_IoTEngineer": "KBJ",
    "P_GameDeveloper": "GIGA", "P_UIUXDesigner": "GIGA", "P_XRDeveloper": "GIGA",
    "P_AlgorithmEngineer": "AP",
    "P_OptimizationAnalyst": "PKT", "P_ForecastingAnalyst": "PKT",
}

# ---------------------------------------------------------- Mahasiswa dummy
# Riwayat mata kuliah wajib per semester, dengan nilai yang bervariasi.
_SEM = {
    1: {"MK_Kalkulus1": 78, "MK_DasarPemrograman": 86, "MK_SistemDigital": 80, "MK_AljabarLinier": 76, "MK_SistemBasisData": 84},
    2: {"MK_StrukturData": 82, "MK_SistemOperasi": 75, "MK_OrganisasiKomputer": 77, "MK_KomputasiNumerik": 72,
        "MK_Kalkulus2": 70, "MK_PTEIC": 88},
    3: {"MK_PemrogramanWeb": 85, "MK_PBO": 83, "MK_JaringanKomputer": 78, "MK_TeoriGraf": 74,
        "MK_MatematikaDiskrit": 76, "MK_KonsepKA": 81, "MK_KPPL": 84},
    4: {"MK_PemrogramanJaringan": 79, "MK_ProbStat": 80, "MK_Otomata": 73, "MK_ManajemenBasisData": 82,
        "MK_PAA": 77, "MK_PembelajaranMesin": 83, "MK_PPL": 81},
    5: {"MK_PBKK": 86, "MK_KeamananInformasi": 79, "MK_PemodelanSimulasi": 78, "MK_GrafikaKomputer": 80, "MK_RSBP": 84},
    6: {"MK_BahasaInggris": 85, "MK_Technopreneurship": 82, "MK_Agama": 88, "MK_Kewarganegaraan": 84,
        "MK_PPB": 80, "MK_IMK": 83, "MK_Capstone": 85, "MK_KerjaPraktik": 87},
    7: {"MK_BahasaIndonesia": 84, "MK_Pancasila": 86, "MK_ATTD": 82, "MK_EtikaProfesi": 85, "MK_ProposalTA": 80},
}


def wajib_sampai(s, **ubah):
    """Riwayat wajib semester 1..s; ubah=nilai baru, None (kosong), atau 'HAPUS'."""
    d = {}
    for i in range(1, s + 1):
        d.update(_SEM[i])
    for k, v in ubah.items():
        if v == "HAPUS":
            d.pop(k, None)
        else:
            d[k] = v
    return d


# id: (nama, semester saat ini, targetProfesi|None, {mk: nilai|None}, keterangan)
MAHASISWA = {
    "M01": ("Andi", 7, "P_DataScientist",
            {**wajib_sampai(6), "MK_DataMining": 84, "MK_DeepLearning": 80},
            "Skenario 1: kecocokan profesi Data Scientist"),
    "M02": ("Bunga", 7, "P_SecurityEngineer",
            {**wajib_sampai(6), "MK_TeknologiAntarJaringan": 77},
            "Skenario 2: kesenjangan Cyber Security Engineer dan rekomendasi RMK AJK"),
    "M03": ("Citra", 4, "P_SecurityEngineer",
            wajib_sampai(3, MK_SistemOperasi=45, MK_JaringanKomputer="HAPUS"),
            "Skenario 3: prasyarat berantai (Sistem Operasi tidak lulus, Jaringan Komputer belum bisa diambil)"),
    "M04": ("Dimas", 6, "P_DataScientist",
            wajib_sampai(5, MK_PembelajaranMesin=None),
            "Skenario 4: nilai Pembelajaran Mesin belum diinput"),
    "M05": ("Eka", 7, "P_GameDeveloper",
            {**wajib_sampai(6), "MK_TeknikPengembanganGame": 88, "MK_Animasi3D": 85, "MK_GameEngine": 84},
            "Game Developer"),
    "M06": ("Fajar", 7, "P_FrontendDeveloper",
            {**wajib_sampai(6), "MK_DesainUX": 86, "MK_RekayasaKebutuhan": 80},
            "Frontend Web Developer"),
    "M07": ("Gita", 5, "P_BackendEngineer",
            wajib_sampai(4),
            "Backend Engineer, belum mengambil mata kuliah pilihan"),
    "M08": ("Hana", 7, "P_MLEngineer",
            {**wajib_sampai(6), "MK_DeepLearning": 85, "MK_PCVK": 80},
            "Machine Learning Engineer"),
    "M09": ("Irfan", 7, "P_DataAnalyst",
            {**wajib_sampai(6), "MK_SistemEnterprise": 79, "MK_TeknikPeramalan": 81},
            "Data / BI Analyst"),
    "M10": ("Joko", 7, "P_CloudEngineer",
            {**wajib_sampai(6), "MK_SistemTerdistribusi": 82},
            "Cloud / DevOps Engineer"),
    "M11": ("Kirana", 2, "P_BackendEngineer",
            wajib_sampai(1),
            "Mahasiswa semester awal, banyak prasyarat belum ditempuh"),
    "M12": ("Lukman", 4, "P_BackendEngineer",
            wajib_sampai(3, MK_StrukturData=70),
            "Mengulang Struktur Data (pengambilan pertama 45, kedua 70)"),
    "M13": ("Maya", 4, "P_AlgorithmEngineer",
            {**wajib_sampai(2, MK_StrukturData=40),
             "MK_MatematikaDiskrit": None, "MK_TeoriGraf": 75, "MK_PemrogramanWeb": 80, "MK_KPPL": 82},
            "Struktur Data tidak lulus (40) dan Matematika Diskrit nilai kosong"),
    "M14": ("Nadia", 8, "P_SecurityEngineer",
            {**wajib_sampai(7), "MK_KeamananJaringan": 85, "MK_KeamananAplikasi": 82,
             "MK_ForensikDigital": 80, "MK_TeknologiAntarJaringan": 78},
            "Cyber Security Engineer dengan kompetensi lengkap"),
    "M15": ("Oscar", 7, None,
            wajib_sampai(6),
            "Belum memilih target profesi"),
    "M16": ("Putri", 7, "P_OptimizationAnalyst",
            {**wajib_sampai(6), "MK_RisetOperasi": 85, "MK_SimulasiSistemDinamik": 80},
            "Simulation and Optimization Analyst (RMK PKT)"),
    "M17": ("Raka", 7, "P_NetworkEngineer",
            {**wajib_sampai(6), "MK_TeknologiAntarJaringan": 80, "MK_JaringanNirkabel": 78},
            "Network Engineer (RMK AJK)"),
}

# ---------------------------------------------------------- Mata kuliah khas RPL/RKA (tanpa padanan TI)
from kb.mahasiswa_tambahan import KHAS_PRODI as _KHAS, KURIKULUM as _KUR  # noqa: E402

_SKS_KHAS = {k: sks for p in ("RPL", "RKA") for _s, k, _n, sks, _pad in _KUR[p]}

MATA_KULIAH_PRODI = {}   # id -> prodi (hanya mata kuliah khas prodi)
for _kode, (_mid, _nama, _sem, _prodi, _komp) in _KHAS.items():
    MATA_KULIAH[_mid] = (_nama, _SKS_KHAS[_kode], _sem, "wajib", None, [], _komp)
    KODE_MK[_mid] = _kode
    MATA_KULIAH_PRODI[_mid] = _prodi

# Pengambilan tambahan (mengulang mata kuliah): (mahasiswa, mk, nilai)
PENGAMBILAN_ULANG = [("M12", "MK_StrukturData", 45)]


# ---------------------------------------------------------- 15 mahasiswa tambahan (TI, RPL, RKA)
from kb.mahasiswa_tambahan import ke_knowledge_base as _kb_tambahan  # noqa: E402

_tambahan, _ulang_tambahan, _prodi_tambahan = _kb_tambahan(MATA_KULIAH, KODE_MK)
MAHASISWA.update(_tambahan)
PENGAMBILAN_ULANG += _ulang_tambahan

# Program studi dan angkatan (kondisi Semester Gasal 2026/2027)
MAHASISWA_PRODI = {sid: ("TI", 2026 - v[1] // 2) for sid, v in MAHASISWA.items()}
MAHASISWA_PRODI.update(_prodi_tambahan)


# ---------------------------------------------------------- Prasyarat per program studi
# Prasyarat di MATA_KULIAH adalah prasyarat S1 Teknik Informatika (TI). RPL dan RKA punya
# kurikulum sendiri: untuk mata kuliah yang ada di kurikulum prodi tersebut (lewat padanan
# di mahasiswa_tambahan.KURIKULUM), prasyarat prodi menggantikan prasyarat TI. Daftar
# kosong berarti "tanpa prasyarat" (eksplisit). Mata kuliah di luar kurikulum prodi
# (mis. pilihan RMK) memakai prasyarat TI.
# Prasyarat yang merujuk mata kuliah tanpa padanan di KB (Analisis dan Perancangan Sistem
# Informasi pada RPL) tidak bisa dimodelkan dan dihilangkan.
_PRASYARAT_RPL = {
    "MK_StrukturData": ["MK_DasarPemrograman"],
    "MK_MatematikaDiskrit": ["MK_Kalkulus1"],
    "MK_RekayasaKebutuhan": ["MK_KPPL"],
    "MK_KomputasiNumerik": ["MK_AljabarLinier"],
    "MK_PemrogramanWeb": ["MK_SistemBasisData"],
    "MK_SistemOperasi": ["MK_SistemDigital", "MK_OrganisasiKomputer"],     # mata kuliah gabungan SO dan Jarkom
    "MK_JaringanKomputer": ["MK_SistemDigital", "MK_OrganisasiKomputer"],
    "MK_PPL": ["MK_PBO", "MK_RekayasaKebutuhan"],
    "MK_TeoriGraf": ["MK_Kalkulus1"],
    "MK_PAA": ["MK_StrukturData"],
    "MK_KonsepKA": ["MK_StrukturData"],
    "MK_PPB": ["MK_PBO"],
    "MK_IMK": ["MK_PBO"],
    "MK_ProbStat": ["MK_MatematikaDiskrit"],
    "MK_Otomata": ["MK_Kalkulus1"],
    "MK_KonstruksiPL": ["MK_PPL"],
    "MK_ArsitekturPL": ["MK_PPL"],
    "MK_PBKK": ["MK_PBO"],
    "MK_KualitasPL": ["MK_PPL"],
    "MK_ManajemenProyekPL": ["MK_PPL"],
    "MK_EvolusiPL": ["MK_PPL"],
    "MK_TugasAkhir": ["MK_ProposalTA"],
}
_PRASYARAT_RKA = {
    "MK_Kalkulus2": ["MK_Kalkulus1"],
    "MK_StrukturData": ["MK_DasarPemrograman"],
    "MK_JaringanKomputer": ["MK_SistemOperasi"],
    "MK_KeamananInformasi": ["MK_JaringanKomputer"],
}


def _bangun_prasyarat_prodi():
    from kb.mahasiswa_tambahan import KURIKULUM
    hasil = {}
    for prodi, eksplisit in (("RPL", _PRASYARAT_RPL), ("RKA", _PRASYARAT_RKA)):
        ids = {mid for _s, _k, _n, _sks, pad in KURIKULUM[prodi] for mid in pad}
        d = {mid: [] for mid in ids}
        for mid, pre in eksplisit.items():
            assert mid in ids, (prodi, mid)
            d[mid] = list(pre)
        hasil[prodi] = d
    return hasil


# prodi -> {mk: [prasyarat]} (hanya mata kuliah yang ada di kurikulum prodi tersebut)
PRASYARAT_PRODI = _bangun_prasyarat_prodi()

SUMBER_PRASYARAT_PRODI = {"TI": SUMBER["S6"], "RPL": SUMBER["S7"], "RKA": SUMBER["S8"]}
SUMBER_PRODI = {"TI": "S1", "RPL": "S7", "RKA": "S8"}

# Mata kuliah wajib per program studi (revisi Desember 2026). Dipakai untuk kompetensi dasar
# (kecocokan spesifik CQ2) dan untuk R10/R11: mata kuliah pilihan TI yang wajib di prodi
# mahasiswa bukan MataKuliahPilihan bagi mahasiswa itu.
WAJIB_PRODI = {
    "TI": sorted(m for m, v in MATA_KULIAH.items() if v[3] == "wajib" and m not in MATA_KULIAH_PRODI),
    "RPL": sorted(PRASYARAT_PRODI["RPL"]),
    "RKA": sorted(PRASYARAT_PRODI["RKA"]),
}
