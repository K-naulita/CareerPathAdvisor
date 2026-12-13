"""
Rencana mengambil mata kuliah pilihan (fakta dasar rencanaAmbil) untuk mahasiswa contoh.

Ini data MASUKAN pengguna, bukan hasil inferensi: aturan R11 menilai kesesuaian tiap rencana
terhadap target profesi. Dipilih mahasiswa semester awal (sebelum 7) dengan satu rencana yang
beragam hasilnya. Mahasiswa lain tidak punya rencana, sehingga R11 tidak menurunkan apa pun.

Berkas Cypher (cypher/career_advisor_neo4j_aturan.cypher) memuat daftar yang sama sebagai
relasi RENCANA_AMBIL; ubah keduanya bersamaan.
"""

RENCANA_CONTOH = {
    "M11": ["MK_KomputasiAwan", "MK_Animasi3D"],
    "M12": ["MK_PemrogramanAntarmuka", "MK_GameEngine"],
    "M13": ["MK_PemrogramanKompetitif", "MK_KomputasiKuantum"],
    "D01": ["MK_TextMining", "MK_GameEdukasi"],
    "D03": ["MK_DesainUX", "MK_BigData"],
    "D12": ["MK_TextMining", "MK_GameEngine"],
    "M03": ["MK_KeamananJaringan", "MK_Animasi3D"],
    "M04": ["MK_BigData", "MK_Animasi3D"],
}
