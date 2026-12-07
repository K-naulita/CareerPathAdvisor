"""
Test case dengan ground truth manual untuk tahap Test & Evaluate (pekan 15-16).

Ground truth (kolom `harapan`) diturunkan MANUAL dari data kurikulum dan aturan R1-R10,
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
MAHASISWA_UJI = {
    "U1": ("Uji batas tepat", 2, None, {"MK_Kalkulus1": 56.0}),
    "U2": ("Uji di bawah batas", 2, None, {"MK_Kalkulus1": 55.0}),
}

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
    dict(id="T12", kelompok="Data kosong", jenis="status", mhs="D13", mk="MK_KualitasPL", harapan="tidak_diketahui",
         deskripsi="Lintas prodi (RKA): nilai Pembelajaran Mesin kosong menahan Kualitas PL",
         dasar="Kualitas PL bersyarat Pembelajaran Mesin; ditempuh, nilai kosong → R7"),
    dict(id="T13", kelompok="Konflik status", jenis="status", mhs="M13", mk="MK_PAA", harapan="tidak_terpenuhi",
         deskripsi="Satu prasyarat gagal (Struktur Data 40), satu kosong (Matematika Diskrit)",
         dasar="Tidak terpenuhi mengalahkan tidak diketahui: R6 menghalangi R7"),
    dict(id="T14", kelompok="Semester awal", jenis="status", mhs="M11", mk="MK_SistemOperasi",
         harapan="tidak_terpenuhi",
         deskripsi="Sistem Operasi bersyarat Organisasi Komputer yang belum ditempuh",
         dasar="R5: Organisasi Komputer (semester 2) belum ditempuh pada semester 2"),
    dict(id="T15", kelompok="Semester awal", jenis="status", mhs="M11", mk="MK_StrukturData", harapan="boleh",
         deskripsi="Struktur Data bersyarat Dasar Pemrograman yang sudah lulus",
         dasar="Dasar Pemrograman lulus (86) → R8"),
    dict(id="T16", kelompok="Kesenjangan", jenis="kurang", mhs="M02",
         harapan={"K_KeamananJaringan", "K_KeamananAplikasi", "K_ForensikDigital"},
         deskripsi="Kesenjangan Cyber Security Engineer untuk M02 (dari RMK TJKSC hanya mengambil Teknologi Antar Jaringan)",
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
         dasar="Mata kuliah gabungan RPL dipetakan ke Sistem Digital dan Organisasi Komputer; Organisasi Komputer lulus → R8"),
    dict(id="T23", kelompok="Lintas prodi", jenis="status", mhs="D12", mk="MK_PembelajaranMesin", harapan="boleh",
         deskripsi="Mahasiswa RKA semester 3 boleh mengambil Pembelajaran Mesin",
         dasar="Konsep KA (RKA semester 2) lulus → R8"),
    dict(id="T24", kelompok="Mata kuliah gagal bukan prasyarat", jenis="tanpa_prasyarat", mk="MK_Otomata", harapan=0,
         deskripsi="D03 gagal Otomata (50), tetapi tidak ada mata kuliah yang bersyarat Otomata",
         dasar="Tidak ada prasyarat(?y, Otomata) pada knowledge base"),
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
    for sid, (nama, sem, target, riwayat) in MAHASISWA_UJI.items():
        kb.tambah_mahasiswa(sid, nama, sem, target, riwayat)
    return Advisor(kb)


@pytest.mark.parametrize("c", CASES, ids=[c["id"] for c in CASES])
def test_ground_truth(adv, c):
    assert cocok(c, py_actual(adv, c)), f"{c['id']}: harapan {c['harapan']}, hasil {py_actual(adv, c)}"
