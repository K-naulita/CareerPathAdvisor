"""
Membangkitkan ontologi OWL career_advisor.owl dari kb/data.py.

Isi ontologi:
- Kelas: Mahasiswa, MataKuliah (MataKuliahWajib, MataKuliahPilihan), RMK,
  Kompetensi, Profesi, Pengambilan
- Object property: mengajarkan, membutuhkan (kompetensiInti, kompetensiPendukung),
  prasyarat, bagianDariRMK, olehMahasiswa, padaMataKuliah, targetProfesi,
  serta relasi turunan menempuh, adaDataNilai, lulus, memilikiKompetensi
- Data property: nilaiAkhir, sks, semester, nama, prodi, kode, wajibDiProdi
- Annotation property: sumber (dipasang pada individu dan pada triple relasi)
- Aturan SWRL R1-R4 (R5-R10 memakai negasi, dijalankan di rule engine Python)

Jalankan:  python kb/build_ontology.py
"""
import os
import sys

from owlready2 import (AnnotationProperty, DataProperty, FunctionalProperty,
                       Imp, ObjectProperty, Thing, get_ontology)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kb import data  # noqa: E402

IRI = "http://its.ac.id/informatika/career-advisor.owl"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "career_advisor.owl")


def build(include_students=True, path=OUT):
    onto = get_ontology(IRI)
    with onto:
        # ------------------------------------------------ kelas
        class Mahasiswa(Thing): pass
        class MataKuliah(Thing): pass
        class MataKuliahWajib(MataKuliah): pass
        class MataKuliahPilihan(MataKuliah): pass
        class RMK(Thing): pass
        class Kompetensi(Thing): pass
        class Profesi(Thing): pass
        class Pengambilan(Thing): pass

        # ------------------------------------------------ annotation
        class sumber(AnnotationProperty): pass
        class label_id(AnnotationProperty): pass

        # ------------------------------------------------ data property
        class nama(DataProperty, FunctionalProperty): range = [str]
        class sks(DataProperty, FunctionalProperty):
            domain = [MataKuliah]; range = [int]
        class semester(DataProperty, FunctionalProperty): range = [int]
        class prodi(DataProperty, FunctionalProperty):
            domain = [Mahasiswa | MataKuliah]; range = [str]   # MataKuliah: hanya mata kuliah khas prodi
        class wajibDiProdi(DataProperty):
            domain = [MataKuliah]; range = [str]   # prodi (TI/RPL/RKA) yang mewajibkan mata kuliah ini
        class angkatan(DataProperty, FunctionalProperty):
            domain = [Mahasiswa]; range = [int]
        class kode(DataProperty, FunctionalProperty):
            domain = [MataKuliah]; range = [str]
        class nilaiAkhir(DataProperty, FunctionalProperty):
            domain = [Pengambilan]; range = [float]

        # ------------------------------------------------ object property (fakta dasar)
        class mengajarkan(ObjectProperty):
            domain = [MataKuliah]; range = [Kompetensi]
        class membutuhkan(ObjectProperty):
            domain = [Profesi]; range = [Kompetensi]
        class kompetensiInti(membutuhkan): pass
        class kompetensiPendukung(membutuhkan): pass
        class prasyarat(ObjectProperty):
            domain = [MataKuliah]; range = [MataKuliah]
        class bagianDariRMK(ObjectProperty, FunctionalProperty):
            domain = [MataKuliahPilihan]; range = [RMK]
        class olehMahasiswa(ObjectProperty, FunctionalProperty):
            domain = [Pengambilan]; range = [Mahasiswa]
        class padaMataKuliah(ObjectProperty, FunctionalProperty):
            domain = [Pengambilan]; range = [MataKuliah]
        class targetProfesi(ObjectProperty, FunctionalProperty):
            domain = [Mahasiswa]; range = [Profesi]
        class rumpunTerdekat(ObjectProperty, FunctionalProperty):
            domain = [Profesi]; range = [RMK]

        # ------------------------------------------------ object property (turunan R1-R4)
        class menempuh(ObjectProperty):
            domain = [Mahasiswa]; range = [MataKuliah]
        class adaDataNilai(ObjectProperty):
            domain = [Mahasiswa]; range = [MataKuliah]
        class lulus(ObjectProperty):
            domain = [Mahasiswa]; range = [MataKuliah]
        class memilikiKompetensi(ObjectProperty):
            domain = [Mahasiswa]; range = [Kompetensi]

        # ------------------------------------------------ individu: RMK
        rmk = {}
        for rid, rnama in data.RMK.items():
            r = RMK(rid); r.nama = rnama; r.sumber = [data.SUMBER["S2"]]
            rmk[rid] = r

        # ------------------------------------------------ individu: kompetensi
        komp = {}
        for kid, knama in data.KOMPETENSI.items():
            k = Kompetensi(kid); k.nama = knama
            komp[kid] = k

        # ------------------------------------------------ individu: mata kuliah
        mk = {}
        for mid, (mnama, msks, msem, jenis, mrmk, _pre, _komp) in data.MATA_KULIAH.items():
            cls = MataKuliahWajib if jenis == "wajib" else MataKuliahPilihan
            m = cls(mid); m.nama = mnama; m.sks = msks; m.semester = msem
            if mid in data.KODE_MK:
                m.kode = data.KODE_MK[mid]
            sp = data.MATA_KULIAH_PRODI.get(mid)
            if sp:
                m.prodi = sp
            m.sumber = [data.SUMBER[data.SUMBER_PRODI[sp] if sp else "S1"]]
            m.wajibDiProdi = [p for p, ids in data.WAJIB_PRODI.items() if mid in ids]
            mk[mid] = m
        for mid, (_n, _s, _sem, _j, mrmk, pre, kl) in data.MATA_KULIAH.items():
            m = mk[mid]
            if mrmk:
                m.bagianDariRMK = rmk[mrmk]
                sumber[m, bagianDariRMK, rmk[mrmk]] = [data.SUMBER["S2"]]
            for p in pre:
                m.prasyarat.append(mk[p])
                sumber[m, prasyarat, mk[p]] = [data.SUMBER["S6"]]
            sk = data.SUMBER[data.SUMBER_PRODI[data.MATA_KULIAH_PRODI.get(mid, "TI")]]
            for k in kl:
                m.mengajarkan.append(komp[k])
                sumber[m, mengajarkan, komp[k]] = [sk + " (isi mata kuliah)"]

        # ------------------------------------------------ individu: profesi
        prof = {}
        for pid, (pnama, psrc, inti, pend) in data.PROFESI.items():
            p = Profesi(pid); p.nama = pnama
            if pid in data.PROFESI_RMK:
                p.rumpunTerdekat = rmk[data.PROFESI_RMK[pid]]
            src = "; ".join(data.SUMBER[s.strip()] for s in psrc.split(";"))
            p.sumber = [src]
            for k in inti:
                p.kompetensiInti.append(komp[k])
                sumber[p, kompetensiInti, komp[k]] = [src + "; bobot sementara dari " + data.SUMBER["S5"]]
            for k in pend:
                p.kompetensiPendukung.append(komp[k])
                sumber[p, kompetensiPendukung, komp[k]] = [src + "; bobot sementara dari " + data.SUMBER["S5"]]
            prof[pid] = p

        # ------------------------------------------------ individu: mahasiswa + pengambilan
        if include_students:
            n = 0
            def pengambilan(mhs, mid, nilai):
                nonlocal n
                n += 1
                e = Pengambilan(f"E{n:03d}_{mhs.name}_{mid[3:]}")
                e.olehMahasiswa = mhs
                e.padaMataKuliah = mk[mid]
                if nilai is not None:
                    e.nilaiAkhir = float(nilai)
                e.sumber = [data.SUMBER["INPUT"]]
            for sid, (snama, ssem, target, riwayat, _ket) in data.MAHASISWA.items():
                s = Mahasiswa(sid); s.nama = snama; s.semester = ssem
                if sid in data.MAHASISWA_PRODI:
                    s.prodi, s.angkatan = data.MAHASISWA_PRODI[sid]
                s.sumber = [data.SUMBER["INPUT"]]
                if target:
                    s.targetProfesi = prof[target]
                for mid, nilai in riwayat.items():
                    pengambilan(s, mid, nilai)
            for sid, mid, nilai in data.PENGAMBILAN_ULANG:
                pengambilan(onto[sid], mid, nilai)

        # ------------------------------------------------ aturan SWRL R1-R4
        b = data.BATAS_LULUS
        rules = [
            ("R1", "Pengambilan(?e), olehMahasiswa(?e, ?m), padaMataKuliah(?e, ?mk) -> menempuh(?m, ?mk)"),
            ("R2", "Pengambilan(?e), olehMahasiswa(?e, ?m), padaMataKuliah(?e, ?mk), nilaiAkhir(?e, ?n) -> adaDataNilai(?m, ?mk)"),
            ("R3", f"Pengambilan(?e), olehMahasiswa(?e, ?m), padaMataKuliah(?e, ?mk), nilaiAkhir(?e, ?n), greaterThanOrEqual(?n, {b}) -> lulus(?m, ?mk)"),
            ("R4", "lulus(?m, ?mk), mengajarkan(?mk, ?k) -> memilikiKompetensi(?m, ?k)"),
        ]
        for rid, txt in rules:
            r = Imp()
            r.set_as_rule(txt)
            r.label = [rid]

    onto.save(file=path, format="rdfxml")
    return onto


if __name__ == "__main__":
    o = build()
    ind = list(o.individuals())
    print(f"Ontologi tersimpan: {OUT}")
    print(f"  individu: {len(ind)}")
    for c in ["MataKuliah", "Kompetensi", "Profesi", "RMK", "Mahasiswa", "Pengambilan"]:
        print(f"  {c}: {len(list(o[c].instances()))}")
