"""
Uji unit mesin penalaran. Test case ground truth ada di tests/test_ground_truth.py.

Jalankan:  pytest -q
"""
import os

import pytest

from advisor.kb_loader import load_kb
from advisor.queries import Advisor

OWL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kb", "career_advisor.owl")


@pytest.fixture(scope="module")
def adv():
    return Advisor(load_kb(OWL))


def test_kb_minimal_50_fakta(adv):
    kb = adv.kb
    n = len(kb.mata_kuliah) + len(kb.kompetensi) + len(kb.profesi) + len(kb.rmk) + len(kb.mahasiswa)
    assert n >= 50


def test_r3_lulus_dan_mengulang(adv):
    # M12: Struktur Data 45 (gagal) lalu 70 (lulus) -> lulus
    assert adv.eng.has("lulus", "M12", "MK_StrukturData")


def test_skenario1_data_scientist_teratas(adv):
    assert adv.cq2_kecocokan("M01")[0]["profesi"] == "P_DataScientist"


def test_skenario2_rekomendasi_tjksc(adv):
    rek = [m for m, _, _ in adv.cq4_rekomendasi("M02")]
    assert "MK_KeamananJaringan" in rek and "MK_KeamananAplikasi" in rek


def test_skenario3_prasyarat_berantai(adv):
    h = adv.cq5_kelayakan("M03", "MK_KeamananJaringan")
    assert h["status"] == "tidak_terpenuhi"
    assert ("MK_SistemOperasi", "tidak lulus, perlu diulang") in h["akar"]


def test_skenario4_tidak_diketahui(adv):
    assert adv.status("M04", "MK_DataMining") == "tidak_diketahui"


def test_prasyarat_gagal_menghalangi(adv):
    # M13: Struktur Data 40 (gagal); konflik gagal+kosong diuji di tests/test_ground_truth.py (T13, U3)
    assert adv.status("M13", "MK_PAA") == "tidak_terpenuhi"


def test_tidak_merekomendasikan_mk_yang_sudah_ditempuh(adv):
    for f in adv.eng.derived("rekomendasiMK"):
        assert not adv.eng.has("menempuh", f[1], f[2])


def test_tanpa_target_tidak_ada_kesenjangan(adv):
    assert adv.cq3_kesenjangan("M15") is None
    assert adv.cq4_rekomendasi("M15") == []


def test_kode_mata_kuliah_resmi(adv):
    assert adv.kb.mata_kuliah["MK_RSBP"]["kode"] == "EF234505"
    assert len(adv.kb.rmk) == 8
