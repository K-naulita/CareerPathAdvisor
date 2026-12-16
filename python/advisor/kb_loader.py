"""
Memuat knowledge base dari ontologi OWL menjadi struktur Python yang dipakai
rule engine. Pengguna (UI) juga bisa menambahkan mahasiswa baru di memori
tanpa mengubah file OWL.
"""
from dataclasses import dataclass, field

from owlready2 import World

from kb import data as kb_data
from kb.data import BATAS_LULUS
from kb.rencana_contoh import RENCANA_CONTOH

IRI = "http://its.ac.id/informatika/career-advisor.owl#"


@dataclass
class KB:
    mata_kuliah: dict = field(default_factory=dict)   # id -> {nama, sks, semester, jenis, rmk, prasyarat[], mengajarkan[]}
    kompetensi: dict = field(default_factory=dict)    # id -> nama
    profesi: dict = field(default_factory=dict)       # id -> {nama, inti[], pendukung[], sumber}
    rmk: dict = field(default_factory=dict)           # id -> nama
    mahasiswa: dict = field(default_factory=dict)     # id -> {nama, semester, target}
    pengambilan: list = field(default_factory=list)   # (eid, mhs, mk, nilai|None)
    sumber: dict = field(default_factory=dict)        # (s, p, o) atau (s,) -> teks sumber
    batas_lulus: float = BATAS_LULUS
    owl_path: str = ""
    prasyarat_prodi: dict = field(default_factory=dict)  # prodi -> {mk: [prasyarat]} (RPL, RKA)
    rencana: dict = field(default_factory=dict)          # mahasiswa -> [mk pilihan yang direncanakan] (fakta rencanaAmbil)
    wajib_prodi: dict = field(default_factory=dict)      # prodi -> set(mk wajib di prodi tersebut)
    _cache_pras: dict = field(default_factory=dict, repr=False)

    def prasyarat_mk(self, prodi, mk):
        """Prasyarat mata kuliah menurut kurikulum prodi; bila prodi tidak mengaturnya, pakai prasyarat TI."""
        khusus = self.prasyarat_prodi.get(prodi or "TI", {})
        return khusus[mk] if mk in khusus else self.mata_kuliah[mk]["prasyarat"]

    def wajib_di(self, prodi, mk):
        """True bila mk wajib di prodi tersebut (dipakai R10/R11 dan kompetensi dasar CQ2)."""
        return mk in self.wajib_prodi.get(prodi or "TI", set())

    def pilihan_bagi(self, prodi, mk):
        """MataKuliahPilihan menurut prodi mahasiswa: pilihan TI yang tidak wajib di prodi itu."""
        return self.mata_kuliah[mk]["jenis"] == "pilihan" and not self.wajib_di(prodi, mk)

    def daftar_prasyarat(self, prodi):
        """Semua pasangan (mk, prasyarat) yang berlaku untuk mahasiswa prodi tersebut."""
        prodi = prodi or "TI"
        if prodi not in self._cache_pras:
            self._cache_pras[prodi] = [(y, z) for y in self.mata_kuliah for z in self.prasyarat_mk(prodi, y)]
        return self._cache_pras[prodi]

    def nama(self, ident):
        for d in (self.mata_kuliah, self.profesi, self.mahasiswa):
            if ident in d:
                return d[ident]["nama"]
        return self.kompetensi.get(ident) or self.rmk.get(ident) or ident

    def tambah_mahasiswa(self, sid, nama, semester, target, riwayat, prodi="TI"):
        """riwayat: {mk_id: nilai float | None}. None = sudah menempuh, nilai kosong."""
        self.hapus_mahasiswa(sid)
        self.mahasiswa[sid] = {"nama": nama, "semester": semester, "target": target, "prodi": prodi}
        self.sumber[(sid,)] = "Input pengguna"
        for i, (mk, nilai) in enumerate(riwayat.items(), 1):
            eid = f"E_{sid}_{i:03d}"
            self.pengambilan.append((eid, sid, mk, None if nilai is None else float(nilai)))
            self.sumber[(eid,)] = "Input pengguna"

    def hapus_mahasiswa(self, sid):
        self.mahasiswa.pop(sid, None)
        self.rencana.pop(sid, None)
        self.pengambilan = [p for p in self.pengambilan if p[1] != sid]


def _src(world, s, p, o):
    sumber = world["http://its.ac.id/informatika/career-advisor.owl#sumber"]
    v = sumber[s, p, o]
    return v[0] if v else ""


def load_kb(owl_path, include_students=True):
    world = World()
    onto = world.get_ontology("file://" + owl_path).load()
    kb = KB(owl_path=owl_path)

    for r in onto.RMK.instances():
        kb.rmk[r.name] = r.nama
    for k in onto.Kompetensi.instances():
        kb.kompetensi[k.name] = k.nama

    for m in onto.MataKuliah.instances():
        jenis = "pilihan" if onto.MataKuliahPilihan in m.is_a else "wajib"
        kb.mata_kuliah[m.name] = {
            "nama": m.nama, "kode": m.kode or "", "sks": m.sks, "semester": m.semester, "jenis": jenis,
            "rmk": m.bagianDariRMK.name if m.bagianDariRMK else None,
            "prasyarat": [p.name for p in m.prasyarat],
            "mengajarkan": [k.name for k in m.mengajarkan],
            "prodi": m.prodi,                      # diisi hanya untuk mata kuliah khas RPL/RKA
        }
        kb.sumber[(m.name,)] = m.sumber[0] if m.sumber else ""
        for p in m.prasyarat:
            kb.sumber[(m.name, "prasyarat", p.name)] = _src(world, m, onto.prasyarat, p)
        for k in m.mengajarkan:
            kb.sumber[(m.name, "mengajarkan", k.name)] = _src(world, m, onto.mengajarkan, k)
        if m.bagianDariRMK:
            kb.sumber[(m.name, "bagianDariRMK", m.bagianDariRMK.name)] = _src(world, m, onto.bagianDariRMK, m.bagianDariRMK)

    for p in onto.Profesi.instances():
        kb.profesi[p.name] = {
            "nama": p.nama,
            "inti": [k.name for k in p.kompetensiInti],
            "pendukung": [k.name for k in p.kompetensiPendukung],
            "sumber": p.sumber[0] if p.sumber else "",
            "rmk": p.rumpunTerdekat.name if p.rumpunTerdekat else None,
        }
        for k in p.kompetensiInti:
            kb.sumber[(p.name, "membutuhkan", k.name)] = _src(world, p, onto.kompetensiInti, k)
        for k in p.kompetensiPendukung:
            kb.sumber[(p.name, "membutuhkan", k.name)] = _src(world, p, onto.kompetensiPendukung, k)

    # Prasyarat: kb/data.py adalah sumber tunggal (ontologi dibangkitkan darinya), sehingga prasyarat
    # TI diambil dari sana agar tetap benar walau berkas OWL belum dibangkitkan ulang.
    for mk, d in kb_data.MATA_KULIAH.items():
        if mk in kb.mata_kuliah:
            kb.mata_kuliah[mk]["prasyarat"] = list(d[5])
            for z in d[5]:
                kb.sumber.setdefault((mk, "prasyarat", z), kb_data.SUMBER["S6"])
    kb.rencana = {s: list(v) for s, v in RENCANA_CONTOH.items()} if include_students else {}
    kb.wajib_prodi = {p: set(v) for p, v in kb_data.WAJIB_PRODI.items()}
    kb.prasyarat_prodi = {p: {mk: list(v) for mk, v in dd.items()} for p, dd in kb_data.PRASYARAT_PRODI.items()}
    for p, dd in kb.prasyarat_prodi.items():
        for mk, pre in dd.items():
            for z in pre:
                kb.sumber.setdefault((mk, "prasyarat", z), kb_data.SUMBER_PRASYARAT_PRODI[p])

    if include_students:
        for s in onto.Mahasiswa.instances():
            kb.mahasiswa[s.name] = {"nama": s.nama, "semester": s.semester, "prodi": s.prodi or "TI",
                                    "angkatan": s.angkatan,
                                    "target": s.targetProfesi.name if s.targetProfesi else None}
            kb.sumber[(s.name,)] = s.sumber[0] if s.sumber else ""
        for e in onto.Pengambilan.instances():
            kb.pengambilan.append((e.name, e.olehMahasiswa.name, e.padaMataKuliah.name, e.nilaiAkhir))
            kb.sumber[(e.name,)] = e.sumber[0] if e.sumber else ""
    world.close()
    return kb
