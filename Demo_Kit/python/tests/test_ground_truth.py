"""
Test case dengan ground truth manual untuk tahap Test & Evaluate (pekan 15-16), termasuk R11 (T30-T42).

Ground truth (kolom `harapan`) diturunkan MANUAL dari data kurikulum dan aturan R1-R11,
tanpa menjalankan mesin penalaran: prasyarat dibaca dari kb/data.py, nilai dari riwayat
mahasiswa, dan batas lulus 56. Alasan penurunan ditulis pada kolom `dasar`. Hasil mesin
baru dibandingkan setelahnya.

Letakkan berkas ini di tests/test_ground_truth.py lalu jalankan:  pytest -q
"""
import os

import pytest

from advisor.kb_loader import load_kb
from advisor.queries import Advisor

OWL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kb", "career_advisor.owl")

# Mahasiswa uji tambahan (dimasukkan lewat input pengguna, tidak ada di knowledge base)
# nama, semester, target, riwayat, prodi (default TI)
MAHASISWA_UJI = {
    "U1": ("Uji batas tepat", 2, None, {"MK_Kalkulus1": 56.0}),
    "U2": ("Uji di bawah batas", 2, None, {"MK_Kalkulus1": 55.0}),
    "U3": ("Uji konflik status", 4, None, {"MK_SistemOperasi": 40.0, "MK_OrganisasiKomputer": None}),
    "U4": ("Uji RPL", 2, None, {"MK_Kalkulus1": 70.0}, "RPL"),
    "U5": ("Uji TI pembanding", 2, None, {"MK_Kalkulus1": 70.0}, "TI"),
    "U6": ("Uji RKA", 1, None, {}, "RKA"),
    "U7": ("Uji TI pembanding RKA", 1, None, {}, "TI"),
    # rencana R11 (rencana diisi pada fixture)
    "U8": ("Uji rencana tanpa target", 3, None, {}),
    "U9": ("Uji rencana sudah ditempuh", 5, "P_BackendEngineer", {"MK_KomputasiKuantum": 80.0}),
    "U10": ("Uji rencana mata kuliah wajib", 3, "P_BackendEngineer", {}),
    # revisi Desember 2026: mata kuliah sedang berjalan = menempuh tanpa nilai (None)
    "U11": ("Uji sedang berjalan", 3, None, {"MK_DasarPemrograman": 80.0, "MK_StrukturData": None}),
}
# Konversi nilai huruf ITS ke angka: batas bawah rentang (dipakai impor transkrip dan input nilai huruf di web)
HURUF = {"A": 86, "AB": 76, "B": 66, "BC": 61, "C": 56, "D": 41, "E": 0}
RENCANA_UJI = {"U8": ["MK_BigData"], "U9": ["MK_KomputasiKuantum"], "U10": ["MK_PBO"]}

# jenis: lulus | status | kurang | rek | data_kurang | kecocokan | akar | peringkat1 | tanpa_prasyarat | properti_pilihan
CASES = [
    dict(id="T01", kelompok="Batas lulus", jenis="lulus", mhs="U1", mk="MK_Kalkulus1", harapan=True,
         deskripsi="Nilai tepat 56 dianggap lulus",
         dasar="R3: nilai ≥ 56 → lulus; 56 memenuhi batas"),
    dict(id="T02", kelompok="Batas lulus", jenis="status", mhs="U1", mk="MK_Kalkulus2", harapan="boleh",
         deskripsi="Prasyarat lulus tepat di batas membuka mata kuliah berikutnya",
         dasar="Kalkulus 2 hanya bersyarat Kalkulus 1; Kalkulus 1 lulus (56) → R8 boleh"),
    dict(id="T03", kelompok="Batas lulus", jenis="lulus", mhs="U2", mk="MK_Kalkulus1", harapan=False,
         deskripsi="Nilai 55 (di bawah batas) tidak lulus",
         dasar="R3 tidak berlaku karena 55 < 56"),
    dict(id="T04", kelompok="Batas lulus", jenis="akar", mhs="U2", mk="MK_Kalkulus2", harapan={"MK_Kalkulus1"},
         deskripsi="Prasyarat ditempuh tetapi tidak lulus menjadi akar penyebab",
         dasar="Kalkulus 1 ada nilai 55, tidak lulus → R6 belumBolehAmbil(Kalkulus 2); akar: Kalkulus 1"),
    dict(id="T05", kelompok="Mengulang", jenis="lulus", mhs="M12", mk="MK_StrukturData", harapan=True,
         deskripsi="Struktur Data diulang (45 lalu 70): lulus",
         dasar="Ada satu pengambilan bernilai 70 ≥ 56 → R3 berlaku; pengambilan gagal tidak membatalkan"),
    dict(id="T06", kelompok="Mengulang", jenis="lulus", mhs="D15", mk="MK_GrafikaKomputer", harapan=True,
         deskripsi="Grafika Komputer diulang (50 lalu 72): lulus",
         dasar="Pengambilan kedua 72 ≥ 56"),
    dict(id="T07", kelompok="Prasyarat berantai", jenis="akar", mhs="M03", mk="MK_KeamananJaringan",
         harapan={"MK_SistemOperasi"},
         deskripsi="Keamanan Jaringan ← Jaringan Komputer ← Sistem Operasi (45, tidak lulus)",
         dasar="Keamanan Jaringan bersyarat Jaringan Komputer (belum ditempuh, bersyarat Sistem Operasi); "
               "Sistem Operasi 45 < 56 → akar: Sistem Operasi"),
    dict(id="T08", kelompok="Prasyarat berantai", jenis="status", mhs="M03", mk="MK_KeamananAplikasi",
         harapan="tidak_terpenuhi",
         deskripsi="Keamanan Aplikasi bersyarat dua mata kuliah, salah satunya gagal",
         dasar="Bersyarat Organisasi Komputer (lulus) dan Sistem Operasi (45, gagal) → R6"),
    dict(id="T09", kelompok="Data kosong", jenis="status", mhs="M04", mk="MK_DeepLearning", harapan="tidak_diketahui",
         deskripsi="Prasyarat Pembelajaran Mesin ditempuh tetapi nilainya kosong",
         dasar="Satu-satunya prasyarat ditempuh, nilai kosong, tidak ada penghalang lain → R7"),
    dict(id="T10", kelompok="Data kosong", jenis="data_kurang", mhs="M04", harapan=["MK_PembelajaranMesin"],
         deskripsi="Daftar nilai yang perlu dilengkapi (CQ8)",
         dasar="Satu-satunya nilai kosong pada riwayat M04 adalah Pembelajaran Mesin"),
    dict(id="T11", kelompok="Data kosong", jenis="data_kurang", mhs="D05", harapan=["MK_KerjaPraktik"],
         deskripsi="Nilai Kerja Praktik belum keluar; bukan prasyarat mata kuliah lain",
         dasar="Satu nilai kosong: Kerja Praktik; tidak ada mata kuliah bersyarat Kerja Praktik"),
    dict(id="T12", kelompok="Data kosong", jenis="status", mhs="D13", mk="MK_DeepLearning", harapan="boleh",
         deskripsi="Lintas prodi (RKA): nilai Pembelajaran Mesin kosong tidak menahan Deep Learning",
         dasar="Kurikulum RKA tidak mensyaratkan apa pun untuk Deep Learning (di TI bersyarat Pembelajaran Mesin, "
               "lihat T09) → tidak ada prasyarat yang gagal atau kosong → R8"),
    dict(id="T13", kelompok="Konflik status", jenis="status", mhs="U3", mk="MK_KeamananAplikasi", harapan="tidak_terpenuhi",
         deskripsi="Satu prasyarat gagal (Sistem Operasi 40), satu kosong (Organisasi Komputer)",
         dasar="Keamanan Aplikasi bersyarat Sistem Operasi dan Organisasi Komputer; Sistem Operasi 40 < 56 → R6, "
               "Organisasi Komputer ditempuh tanpa nilai → R7; tidak terpenuhi mengalahkan tidak diketahui (R6 menghalangi R7)"),
    dict(id="T14", kelompok="Semester awal", jenis="status", mhs="M11", mk="MK_JaringanKomputer",
         harapan="tidak_terpenuhi",
         deskripsi="Jaringan Komputer bersyarat Sistem Operasi yang belum ditempuh",
         dasar="R5: Sistem Operasi (semester 2) belum ditempuh pada semester 2"),
    dict(id="T15", kelompok="Semester awal", jenis="status", mhs="M11", mk="MK_StrukturData", harapan="boleh",
         deskripsi="Struktur Data bersyarat Dasar Pemrograman yang sudah lulus",
         dasar="Dasar Pemrograman lulus (86) → R8"),
    dict(id="T16", kelompok="Kesenjangan", jenis="kurang", mhs="M02",
         harapan={"K_KeamananJaringan", "K_KeamananAplikasi", "K_ForensikDigital"},
         deskripsi="Kesenjangan Cyber Security Engineer untuk M02 (dari RMK AJK hanya mengambil Teknologi Antar Jaringan)",
         dasar="Inti: keamanan informasi, jaringan komputer dimiliki dari mata kuliah wajib; keamanan jaringan dan "
               "keamanan aplikasi hanya dari mata kuliah pilihan; pendukung: forensik digital kurang"),
    dict(id="T17", kelompok="Kesenjangan", jenis="rek", mhs="M02",
         harapan=["MK_KeamananAplikasi|MK_KeamananJaringan", "MK_ForensikDigital"],
         deskripsi="Rekomendasi dan urutannya (bobot inti 2 di depan bobot pendukung 1)",
         dasar="Ketiganya boleh diambil (prasyarat lulus) dan menutup kekurangan; keamanan jaringan dan aplikasi "
               "menutup kompetensi inti (skor 2), forensik digital pendukung (skor 1)"),
    dict(id="T18", kelompok="Kesenjangan", jenis="kurang", mhs="M14", harapan=set(),
         deskripsi="Mahasiswa dengan kompetensi lengkap tidak punya kesenjangan",
         dasar="Seluruh kompetensi inti dan pendukung Security Engineer sudah dimiliki dari riwayat"),
    dict(id="T19", kelompok="Kesenjangan", jenis="kurang", mhs="M15", harapan=None,
         deskripsi="Tanpa target profesi tidak ada kesenjangan",
         dasar="R9 butuh targetProfesi"),
    dict(id="T20", kelompok="Kecocokan", jenis="kecocokan", mhs="M01", profesi="P_DataScientist",
         harapan=(75.0, 50.0),
         deskripsi="Kecocokan keseluruhan 9/12 dan spesifik 3/6",
         dasar="Bobot total 4 inti (8) + 4 pendukung (4) = 12; dimiliki 8 + deep learning 1 = 9 → 75,0%. "
               "Kompetensi pembeda (di luar mata kuliah wajib): data mining 2, deep learning 1, analisis data lanjut 1, "
               "big data 1, NLP 1 = 6; dimiliki 3 → 50,0%"),
    dict(id="T21", kelompok="Kecocokan", jenis="peringkat1", mhs="M01", harapan="P_DataScientist",
         deskripsi="Profesi target berada di peringkat pertama",
         dasar="Spesifik Data Scientist 50,0 dan NLP Engineer 50,0 seri; keseluruhan 75,0 melawan 66,7"),
    dict(id="T22", kelompok="Lintas prodi", jenis="status", mhs="D08", mk="MK_SistemOperasi", harapan="boleh",
         deskripsi="Padanan RPL: Sistem Digital dan Organisasi Komputer menjadi dua mata kuliah KB",
         dasar="Kurikulum RPL: Sistem Operasi bersyarat Sistem Digital dan Organisasi Komputer; keduanya berasal dari "
               "satu mata kuliah gabungan semester 1 yang lulus → R8"),
    dict(id="T23", kelompok="Lintas prodi", jenis="status", mhs="D12", mk="MK_PembelajaranMesin", harapan="boleh",
         deskripsi="Mahasiswa RKA semester 3 boleh mengambil Pembelajaran Mesin",
         dasar="Kurikulum RKA tidak mensyaratkan apa pun untuk Pembelajaran Mesin → R8"),
    dict(id="T24", kelompok="Mata kuliah gagal bukan prasyarat", jenis="tanpa_prasyarat", mk="MK_Otomata", harapan=0,
         deskripsi="D03 gagal Otomata (50), tetapi tidak ada mata kuliah yang bersyarat Otomata",
         dasar="Tidak ada prasyarat(?y, Otomata) pada knowledge base"),
    dict(id="T26", kelompok="Prasyarat per prodi", jenis="status", mhs="U4", mk="MK_MatematikaDiskrit", harapan="boleh",
         deskripsi="RPL: Matematika Diskrit bersyarat Kalkulus 1",
         dasar="Kurikulum RPL: Matematika Diskrit bersyarat Kalkulus 1; Kalkulus 1 lulus (70) → R8"),
    dict(id="T27", kelompok="Prasyarat per prodi", jenis="status", mhs="U5", mk="MK_MatematikaDiskrit",
         harapan="tidak_terpenuhi",
         deskripsi="TI: riwayat sama dengan U4, tetapi Matematika Diskrit bersyarat Kalkulus 2",
         dasar="Kurikulum TI: Matematika Diskrit bersyarat Kalkulus 2 yang belum ditempuh → R5"),
    dict(id="T28", kelompok="Prasyarat per prodi", jenis="status", mhs="U6", mk="MK_PembelajaranMesin", harapan="boleh",
         deskripsi="RKA: Pembelajaran Mesin tanpa prasyarat, mahasiswa belum punya riwayat",
         dasar="Kurikulum RKA tidak mensyaratkan apa pun untuk Pembelajaran Mesin → R8"),
    dict(id="T29", kelompok="Prasyarat per prodi", jenis="status", mhs="U7", mk="MK_PembelajaranMesin",
         harapan="tidak_terpenuhi",
         deskripsi="TI: tanpa riwayat, Pembelajaran Mesin bersyarat Konsep KA",
         dasar="Kurikulum TI: Pembelajaran Mesin bersyarat Konsep KA yang belum ditempuh → R5"),
    dict(id="T30", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="M12", mk="MK_PemrogramanAntarmuka",
         harapan="sangat_sesuai",
         deskripsi="Rencana mengajarkan kompetensi inti target yang masih kurang",
         dasar="Target Backend Engineer; Pemrograman Antarmuka mengajarkan API (inti) yang belum dimiliki M12; "
               "prasyarat Pemrograman Web lulus → R8 boleh → R11a"),
    dict(id="T31", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="M13", mk="MK_KomputasiKuantum",
         harapan="cukup_sesuai",
         deskripsi="Rencana hanya menutup kompetensi pendukung",
         dasar="Target Algorithm Engineer; Komputasi Kuantum mengajarkan komputasi kuantum (pendukung) yang belum dimiliki; "
               "tanpa prasyarat → R11b"),
    dict(id="T32", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="M12", mk="MK_GameEngine",
         harapan="kurang_sesuai",
         deskripsi="Rencana tidak menutup kesenjangan target",
         dasar="Game Engine mengajarkan pengembangan game, yang tidak dibutuhkan Backend Engineer → R11c"),
    dict(id="T33", kelompok="Rencana pilihan (R11)", jenis="dibantu", mhs="M12", mk="MK_GameEngine",
         harapan="P_GameDeveloper",
         deskripsi="Profesi yang paling dibantu rencana yang kurang sesuai",
         dasar="Pengembangan game adalah kompetensi inti Game Developer (bobot 2) dan hanya pendukung XR Developer (bobot 1)"),
    dict(id="T34", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="M03", mk="MK_KeamananJaringan",
         harapan="belum_boleh",
         deskripsi="Rencana yang prasyaratnya belum terpenuhi tidak dinilai kesesuaiannya",
         dasar="Keamanan Jaringan bersyarat Jaringan Komputer yang belum ditempuh M03 → R5, bukan R11"),
    dict(id="T35", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="M11", mk="MK_Animasi3D",
         harapan="kurang_sesuai",
         deskripsi="Semester awal: rencana animasi 3D untuk target Backend",
         dasar="Animasi 3D tidak dibutuhkan Backend Engineer → R11c"),
    dict(id="T36", kelompok="Rencana pilihan (R11)", jenis="dibantu", mhs="M11", mk="MK_Animasi3D",
         harapan="P_XRDeveloper",
         deskripsi="Animasi 3D paling membantu XR Developer",
         dasar="Animasi 3D adalah kompetensi inti XR Developer (2) dan hanya pendukung Game Developer (1)"),
    dict(id="T37", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="M04", mk="MK_BigData",
         harapan="cukup_sesuai",
         deskripsi="Big Data adalah kompetensi pendukung Data Scientist yang belum dimiliki",
         dasar="Prasyarat Manajemen Basis Data lulus; Big Data pendukung → R11b"),
    dict(id="T38", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="D03", mk="MK_DesainUX",
         harapan="sangat_sesuai",
         deskripsi="Desain UX menutup kompetensi inti UI/UX Designer",
         dasar="UX Design inti UI/UX Designer dan belum dimiliki D03; tanpa prasyarat → R11a"),
    dict(id="T39", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="U8", mk="MK_BigData",
         harapan="tanpa_target",
         deskripsi="Tanpa target profesi rencana tidak dapat dinilai",
         dasar="R11 butuh targetProfesi"),
    dict(id="T40", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="U9", mk="MK_KomputasiKuantum",
         harapan="sudah_ditempuh",
         deskripsi="Rencana mata kuliah yang sudah ditempuh tidak dinilai",
         dasar="R11 mensyaratkan ¬menempuh"),
    dict(id="T41", kelompok="Rencana pilihan (R11)", jenis="rencana", mhs="U10", mk="MK_PBO",
         harapan="bukan_pilihan",
         deskripsi="Rencana mata kuliah wajib tidak dinilai",
         dasar="R11 mensyaratkan MataKuliahPilihan; PBO adalah mata kuliah wajib"),
    dict(id="T42", kelompok="Rencana pilihan (R11)", jenis="jumlah_r11", harapan=(3, 4, 7),
         deskripsi="Jumlah penilaian dari 16 rencana contoh: 3 sangat, 4 cukup, 7 kurang sesuai (1 belum boleh, 1 wajib di prodi)",
         dasar="Sangat: Pemrograman Antarmuka (M12), Pemrograman Kompetitif (M13), Desain UX (D03). "
               "Text Mining (D12) wajib di RKA sehingga tidak dinilai sebagai pilihan (revisi Desember 2026). "
               "Cukup: Komputasi Awan (M11), Komputasi Kuantum (M13), Text Mining (D01), Big Data (M04). "
               "Kurang: Animasi 3D (M11, M03, M04), Game Engine (M12, D12), Game Edukasi (D01), Big Data (D03). "
               "Keamanan Jaringan (M03) belum boleh"),
    # ---- revisi Desember 2026 (butuh perubahan engine Python yang sama dengan web; lihat CATATAN_REVISI.md)
    dict(id="T43", kelompok="Lintas prodi", jenis="rencana", mhs="D12", mk="MK_TextMining", harapan="wajib_prodi",
         deskripsi="Mata kuliah pilihan TI yang wajib di RKA tidak dinilai sebagai rencana pilihan",
         dasar="Text Mining tercantum di kurikulum wajib RKA (S8) -> bukan MataKuliahPilihan bagi mahasiswa RKA"),
    dict(id="T44", kelompok="Lintas prodi", jenis="asal", mhs="D10", mk="MK_PengujianPL", k="K_PengujianPL", harapan=True,
         deskripsi="Mata kuliah khas RPL tanpa padanan TI ikut memberi kompetensi",
         dasar="D10 lulus Pengujian Perangkat Lunak (87); mata kuliah itu mengajarkan pengujian PL -> R4"),
    dict(id="T45", kelompok="Lintas prodi", jenis="bukan_rek", mhs="D13", mk="MK_DeepLearning", harapan=True,
         deskripsi="Deep Learning tidak direkomendasikan sebagai pilihan untuk mahasiswa RKA",
         dasar="Deep learning kurang untuk target CV Engineer, tetapi Deep Learning wajib di RKA -> R10 tidak berlaku"),
    dict(id="T46", kelompok="Kecocokan", jenis="dasar", prodi="RKA", k="K_DeepLearning", harapan=True,
         deskripsi="Untuk RKA, deep learning termasuk kompetensi dasar (bukan pembeda minat)",
         dasar="Deep Learning wajib di RKA"),
    dict(id="T47", kelompok="Kecocokan", jenis="dasar", prodi="TI", k="K_DeepLearning", harapan=False,
         deskripsi="Untuk TI, deep learning tetap kompetensi pembeda",
         dasar="Deep Learning adalah mata kuliah pilihan di TI"),
    dict(id="T48", kelompok="Data kosong", jenis="status", mhs="U11", mk="MK_PAA", harapan="tidak_diketahui",
         deskripsi="Prasyarat yang sedang berjalan menghasilkan tidak diketahui, bukan tidak terpenuhi",
         dasar="Struktur Data sedang ditempuh (menempuh, nilai belum ada) -> R7"),
    dict(id="T49", kelompok="Batas lulus", jenis="huruf", huruf="C", harapan=True,
         deskripsi="Nilai huruf C dihitung 56 sehingga lulus", dasar="C = 56-60; batas bawah 56 >= 56 -> R3"),
    dict(id="T50", kelompok="Batas lulus", jenis="huruf", huruf="D", harapan=False,
         deskripsi="Nilai huruf D tidak lulus", dasar="D = 41-55; 41 < 56"),
    dict(id="T25", kelompok="Properti", jenis="properti_pilihan", harapan=True,
         deskripsi="Semua rekomendasi adalah mata kuliah pilihan yang belum ditempuh",
         dasar="R10 mensyaratkan MataKuliahPilihan dan ¬menempuh"),
]


def py_actual(adv, c):
    j = c["jenis"]
    e = adv.eng
    if j == "lulus":
        return e.has("lulus", c["mhs"], c["mk"])
    if j == "status":
        return adv.status(c["mhs"], c["mk"])
    if j == "akar":
        return {z for z, _ in adv.cq5_kelayakan(c["mhs"], c["mk"])["akar"]}
    if j == "data_kurang":
        return adv.cq8_data_kurang(c["mhs"])
    if j == "kurang":
        g = adv.cq3_kesenjangan(c["mhs"])
        return None if g is None else {x["kompetensi"] for x in g}
    if j == "rek":
        return [(m, skor) for m, _, skor in adv.cq4_rekomendasi(c["mhs"])]
    if j == "kecocokan":
        r = next(x for x in adv.cq2_kecocokan(c["mhs"]) if x["profesi"] == c["profesi"])
        return (r["persen"], r["persen_spesifik"])
    if j == "peringkat1":
        return adv.cq2_kecocokan(c["mhs"])[0]["profesi"]
    if j == "tanpa_prasyarat":
        return sum(1 for d in adv.kb.mata_kuliah.values() if c["mk"] in d["prasyarat"])
    if j == "rencana":
        return adv.cq9_evaluasi_rencana(c["mhs"], c["mk"])["status"]
    if j == "dibantu":
        return adv.cq9_evaluasi_rencana(c["mhs"], c["mk"])["profesi_dibantu"][0][0]
    if j == "jumlah_r11":
        return tuple(len(e.derived(x)) for x in ("sangatSesuai", "cukupSesuai", "kurangSesuai"))
    if j == "asal":
        return (e.has("lulus", c["mhs"], c["mk"]) and c["k"] in adv.kb.mata_kuliah[c["mk"]]["mengajarkan"]
                and e.has("memilikiKompetensi", c["mhs"], c["k"]))
    if j == "bukan_rek":
        return not e.has("rekomendasiMK", c["mhs"], c["mk"])
    if j == "dasar":
        return c["k"] in adv.kompetensi_dasar(c["prodi"])
    if j == "huruf":
        return HURUF[c["huruf"]] >= 56
    if j == "properti_pilihan":
        return all(adv.kb.mata_kuliah[f[2]]["jenis"] == "pilihan" and not e.has("menempuh", f[1], f[2])
                   for f in e.derived("rekomendasiMK"))
    raise ValueError(j)


def cocok(c, aktual):
    """Bandingkan hasil dengan ground truth (urutan rekomendasi: kelompok skor sama boleh tertukar)."""
    h = c["harapan"]
    if c["jenis"] == "rek":
        if [m for m, _ in aktual][-1:] != [h[-1]] or len(aktual) != len(h) + 1:
            return False
        depan = {m for m, _ in aktual[:2]}
        return depan == set(h[0].split("|")) and aktual[0][1] > aktual[-1][1]
    return aktual == h


@pytest.fixture(scope="module")
def adv():
    kb = load_kb(OWL)
    for sid, (nama, sem, target, riwayat, *prodi) in MAHASISWA_UJI.items():
        kb.tambah_mahasiswa(sid, nama, sem, target, riwayat, *(prodi or ["TI"]))
    kb.rencana.update(RENCANA_UJI)
    return Advisor(kb)


@pytest.mark.parametrize("c", CASES, ids=[c["id"] for c in CASES])
def test_ground_truth(adv, c):
    assert cocok(c, py_actual(adv, c)), f"{c['id']}: harapan {c['harapan']}, hasil {py_actual(adv, c)}"
