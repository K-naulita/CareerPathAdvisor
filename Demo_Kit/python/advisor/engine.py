"""
Rule engine forward chaining bertingkat (stratified) untuk aturan R1-R11.

Tahap eksekusi (Subbab 5.2 proposal):
  tahap 1: R1, R2, R3, R4   (positif; setara aturan SWRL di ontologi)
  tahap 2: R5, R6, R9       (negasi atas hasil tahap 1)
  tahap 3: R7               (negasi atas hasil tahap 1-2)
  tahap 4: R8
  tahap 5: R10
  tahap 6: R11a             (sangat sesuai; rencana mengambil mata kuliah pilihan)
  tahap 7: R11b             (cukup sesuai; negasi atas R11a)
  tahap 8: R11c             (kurang sesuai; negasi atas R11a dan R11b)

MataKuliahPilihan pada R10 dan R11 dibaca per prodi: mata kuliah pilihan TI yang wajib di
prodi mahasiswa (wajibDiProdi) bukan pilihan bagi mahasiswa itu (revisi Desember 2026).

Negasi (¬) memakai negation as failure dengan closed-world assumption
terbatas: ¬p(x) benar jika p(x) tidak ada di himpunan fakta SETELAH tahap yang
menghasilkan p selesai. Karena itu aturan berlapis tidak pernah membaca
predikat yang masih bisa bertambah.

Setiap fakta turunan menyimpan jejak: aturan yang menurunkannya, premis
positif, dan premis negatif. Jejak ini dipakai untuk penjelasan (CQ7).
"""
from collections import defaultdict

ATURAN = {
    "R1": "Pengambilan(?e) ∧ olehMahasiswa(?e, ?m) ∧ padaMataKuliah(?e, ?mk) → menempuh(?m, ?mk)",
    "R2": "Pengambilan(?e) ∧ olehMahasiswa(?e, ?m) ∧ padaMataKuliah(?e, ?mk) ∧ nilaiAkhir(?e, ?n) → adaDataNilai(?m, ?mk)",
    "R3": "Pengambilan(?e) ∧ olehMahasiswa(?e, ?m) ∧ padaMataKuliah(?e, ?mk) ∧ nilaiAkhir(?e, ?n) ∧ ?n ≥ batasLulus → lulus(?m, ?mk)",
    "R4": "lulus(?m, ?mk) ∧ mengajarkan(?mk, ?k) → memilikiKompetensi(?m, ?k)",
    "R5": "Mahasiswa(?m) ∧ prodi(?m, ?d) ∧ prasyarat(?y, ?z, ?d) ∧ ¬menempuh(?m, ?z) → belumBolehAmbil(?m, ?y)",
    "R6": "Mahasiswa(?m) ∧ prodi(?m, ?d) ∧ prasyarat(?y, ?z, ?d) ∧ adaDataNilai(?m, ?z) ∧ ¬lulus(?m, ?z) → belumBolehAmbil(?m, ?y)",
    "R7": "Mahasiswa(?m) ∧ prodi(?m, ?d) ∧ prasyarat(?y, ?z, ?d) ∧ menempuh(?m, ?z) ∧ ¬adaDataNilai(?m, ?z) ∧ ¬belumBolehAmbil(?m, ?y) → tidakDiketahui(?m, ?y)",
    "R8": "Mahasiswa(?m) ∧ MataKuliah(?y) ∧ ¬belumBolehAmbil(?m, ?y) ∧ ¬tidakDiketahui(?m, ?y) → bolehAmbil(?m, ?y)",
    "R9": "Mahasiswa(?m) ∧ targetProfesi(?m, ?p) ∧ membutuhkan(?p, ?k) ∧ ¬memilikiKompetensi(?m, ?k) → kurangKompetensi(?m, ?k)",
    "R10": "kurangKompetensi(?m, ?k) ∧ mengajarkan(?mk, ?k) ∧ MataKuliahPilihan(?mk) ∧ prodi(?m, ?d) ∧ ¬wajibDiProdi(?mk, ?d) ∧ ¬menempuh(?m, ?mk) ∧ bolehAmbil(?m, ?mk) → rekomendasiMK(?m, ?mk)",
    "R11a": "rencanaAmbil(?m, ?mk) ∧ MataKuliahPilihan(?mk) ∧ prodi(?m, ?d) ∧ ¬wajibDiProdi(?mk, ?d) ∧ ¬menempuh(?m, ?mk) ∧ bolehAmbil(?m, ?mk) ∧ targetProfesi(?m, ?p) ∧ kompetensiInti(?p, ?k) ∧ kurangKompetensi(?m, ?k) ∧ mengajarkan(?mk, ?k) → sangatSesuai(?m, ?mk)",
    "R11b": "rencanaAmbil(?m, ?mk) ∧ MataKuliahPilihan(?mk) ∧ prodi(?m, ?d) ∧ ¬wajibDiProdi(?mk, ?d) ∧ ¬menempuh(?m, ?mk) ∧ bolehAmbil(?m, ?mk) ∧ targetProfesi(?m, ?p) ∧ kompetensiPendukung(?p, ?k) ∧ kurangKompetensi(?m, ?k) ∧ mengajarkan(?mk, ?k) ∧ ¬sangatSesuai(?m, ?mk) → cukupSesuai(?m, ?mk)",
    "R11c": "rencanaAmbil(?m, ?mk) ∧ MataKuliahPilihan(?mk) ∧ prodi(?m, ?d) ∧ ¬wajibDiProdi(?mk, ?d) ∧ ¬menempuh(?m, ?mk) ∧ bolehAmbil(?m, ?mk) ∧ targetProfesi(?m, ?p) ∧ ¬sangatSesuai(?m, ?mk) ∧ ¬cukupSesuai(?m, ?mk) → kurangSesuai(?m, ?mk)",
}

TAHAP = [["R1", "R2", "R3", "R4"], ["R5", "R6", "R9"], ["R7"], ["R8"], ["R10"], ["R11a"], ["R11b"], ["R11c"]]


class Engine:
    def __init__(self, kb, only=None, rencana=None):
        """only: daftar id mahasiswa yang diproses (None = semua).
        rencana: {id mahasiswa: [id mata kuliah pilihan yang direncanakan]} sebagai fakta dasar
        rencanaAmbil; bila None dipakai kb.rencana (kosong jika KB tidak punya)."""
        self.kb = kb
        self.rencana = getattr(kb, "rencana", {}) if rencana is None else rencana
        self.students = [s for s in kb.mahasiswa if only is None or s in only]
        self.facts = set()
        self.trace = {}                 # fakta turunan -> (aturan, premis+, premis-)
        self.firing_log = []            # (tahap, aturan, fakta)
        self._idx = defaultdict(set)    # (pred, arg0) -> set(fakta)
        self._load_base()

    # ------------------------------------------------------------ fakta dasar
    def _add(self, fact, rule=None, pos=(), neg=(), tahap=0):
        baru = fact not in self.facts
        if baru:
            self.facts.add(fact)
            self._idx[(fact[0], fact[1] if len(fact) > 1 else None)].add(fact)
        if rule:
            # satu fakta bisa diturunkan lewat beberapa jalur (mis. dua prasyarat gagal);
            # semua jalur disimpan agar penjelasan lengkap
            d = (rule, tuple(pos), tuple(neg))
            jalur = self.trace.setdefault(fact, [])
            if d not in jalur:
                jalur.append(d)
                self.firing_log.append((tahap, rule, fact))
        return baru

    def has(self, *fact):
        return tuple(fact) in self.facts

    def _load_base(self):
        kb = self.kb
        for mk, d in kb.mata_kuliah.items():
            self._add(("MataKuliah", mk))
            if d["jenis"] == "pilihan":
                self._add(("MataKuliahPilihan", mk))
            for z in d["prasyarat"]:
                self._add(("prasyarat", mk, z))
            for k in d["mengajarkan"]:
                self._add(("mengajarkan", mk, k))
        for p, d in kb.profesi.items():
            for k in d["inti"] + d["pendukung"]:
                self._add(("membutuhkan", p, k))     # kompetensiInti/Pendukung ⊑ membutuhkan
        for p, d in kb.profesi.items():
            for k in d["inti"]:
                self._add(("kompetensiInti", p, k))
            for k in d["pendukung"]:
                self._add(("kompetensiPendukung", p, k))
        for s in self.students:
            self._add(("Mahasiswa", s))
            if kb.mahasiswa[s]["target"]:
                self._add(("targetProfesi", s, kb.mahasiswa[s]["target"]))
        for s in self.students:
            for mk in self.rencana.get(s, []):
                if mk in kb.mata_kuliah:
                    self._add(("rencanaAmbil", s, mk))
        for eid, s, mk, nilai in kb.pengambilan:
            if s not in self.students:
                continue
            self._add(("Pengambilan", eid))
            self._add(("olehMahasiswa", eid, s))
            self._add(("padaMataKuliah", eid, mk))
            if nilai is not None:
                self._add(("nilaiAkhir", eid, nilai))

    # ------------------------------------------------------------ helper
    def _prasyarat(self, s):
        """Pasangan (mk, prasyarat) menurut kurikulum prodi mahasiswa s (TI bila tidak ada data prodi)."""
        return self.kb.daftar_prasyarat(self.kb.mahasiswa[s].get("prodi"))

    # ------------------------------------------------------------ tahap 1
    def _tahap1(self):
        kb = self.kb
        for eid, s, mk, nilai in kb.pengambilan:
            if s not in self.students:
                continue
            base = [("Pengambilan", eid), ("olehMahasiswa", eid, s), ("padaMataKuliah", eid, mk)]
            self._add(("menempuh", s, mk), "R1", base, tahap=1)
            if nilai is not None:
                pos = base + [("nilaiAkhir", eid, nilai)]
                self._add(("adaDataNilai", s, mk), "R2", pos, tahap=1)
                if nilai >= kb.batas_lulus:
                    self._add(("lulus", s, mk), "R3", pos + [("≥", nilai, kb.batas_lulus)], tahap=1)
        for f in [f for f in self.facts if f[0] == "lulus"]:
            _, s, mk = f
            for k in kb.mata_kuliah[mk]["mengajarkan"]:
                self._add(("memilikiKompetensi", s, k), "R4", [f, ("mengajarkan", mk, k)], tahap=1)

    # ------------------------------------------------------------ tahap 2
    def _tahap2(self):
        for s in self.students:
            for y, z in self._prasyarat(s):
                if not self.has("menempuh", s, z):                                   # R5
                    self._add(("belumBolehAmbil", s, y), "R5",
                              [("Mahasiswa", s), ("prasyarat", y, z)], [("menempuh", s, z)], tahap=2)
                if self.has("adaDataNilai", s, z) and not self.has("lulus", s, z):  # R6
                    self._add(("belumBolehAmbil", s, y), "R6",
                              [("Mahasiswa", s), ("prasyarat", y, z), ("adaDataNilai", s, z)],
                              [("lulus", s, z)], tahap=2)
            tgt = self.kb.mahasiswa[s]["target"]
            if tgt:                                                                    # R9
                for f in [f for f in self.facts if f[0] == "membutuhkan" and f[1] == tgt]:
                    k = f[2]
                    if not self.has("memilikiKompetensi", s, k):
                        self._add(("kurangKompetensi", s, k), "R9",
                                  [("Mahasiswa", s), ("targetProfesi", s, tgt), f],
                                  [("memilikiKompetensi", s, k)], tahap=2)

    # ------------------------------------------------------------ tahap 3
    def _tahap3(self):
        for s in self.students:
            for y, z in self._prasyarat(s):
                if (self.has("menempuh", s, z) and not self.has("adaDataNilai", s, z)
                        and not self.has("belumBolehAmbil", s, y)):
                    self._add(("tidakDiketahui", s, y), "R7",
                              [("Mahasiswa", s), ("prasyarat", y, z), ("menempuh", s, z)],
                              [("adaDataNilai", s, z), ("belumBolehAmbil", s, y)], tahap=3)

    # ------------------------------------------------------------ tahap 4
    def _tahap4(self):
        for s in self.students:
            for y in self.kb.mata_kuliah:
                if not self.has("belumBolehAmbil", s, y) and not self.has("tidakDiketahui", s, y):
                    self._add(("bolehAmbil", s, y), "R8", [("Mahasiswa", s), ("MataKuliah", y)],
                              [("belumBolehAmbil", s, y), ("tidakDiketahui", s, y)], tahap=4)

    # ------------------------------------------------------------ tahap 5
    def _tahap5(self):
        for f in [f for f in self.facts if f[0] == "kurangKompetensi"]:
            _, s, k = f
            for mk, d in self.kb.mata_kuliah.items():
                prodi = self.kb.mahasiswa[s].get("prodi") or "TI"
                if (k in d["mengajarkan"] and self.kb.pilihan_bagi(prodi, mk)
                        and not self.has("menempuh", s, mk) and self.has("bolehAmbil", s, mk)):
                    self._add(("rekomendasiMK", s, mk), "R10",
                              [f, ("mengajarkan", mk, k), ("MataKuliahPilihan", mk), ("prodi", s, prodi), ("bolehAmbil", s, mk)],
                              [("menempuh", s, mk), ("wajibDiProdi", mk, prodi)], tahap=5)

    # ------------------------------------------------------------ tahap 6-8 (R11)
    def _rencana_layak(self, s):
        """Rencana mengambil mata kuliah pilihan yang belum ditempuh dan boleh diambil (premis bersama R11)."""
        return [f[2] for f in self.derived("rencanaAmbil", s)
                if f[2] in self.kb.mata_kuliah and self.kb.pilihan_bagi(self.kb.mahasiswa[s].get("prodi"), f[2])
                and not self.has("menempuh", s, f[2]) and self.has("bolehAmbil", s, f[2])]

    def _r11_dasar(self, s, mk):
        return [("rencanaAmbil", s, mk), ("MataKuliahPilihan", mk), ("bolehAmbil", s, mk)]

    def _tahap6(self):                                                                 # R11a
        for s in self.students:
            tgt = self.kb.mahasiswa[s]["target"]
            if not tgt:
                continue
            for mk in self._rencana_layak(s):
                for k in self.kb.mata_kuliah[mk]["mengajarkan"]:
                    if self.has("kompetensiInti", tgt, k) and self.has("kurangKompetensi", s, k):
                        self._add(("sangatSesuai", s, mk), "R11a",
                                  self._r11_dasar(s, mk) + [("targetProfesi", s, tgt), ("kompetensiInti", tgt, k),
                                                            ("kurangKompetensi", s, k), ("mengajarkan", mk, k)],
                                  [("menempuh", s, mk)], tahap=6)

    def _tahap7(self):                                                                 # R11b
        for s in self.students:
            tgt = self.kb.mahasiswa[s]["target"]
            if not tgt:
                continue
            for mk in self._rencana_layak(s):
                if self.has("sangatSesuai", s, mk):
                    continue
                for k in self.kb.mata_kuliah[mk]["mengajarkan"]:
                    if self.has("kompetensiPendukung", tgt, k) and self.has("kurangKompetensi", s, k):
                        self._add(("cukupSesuai", s, mk), "R11b",
                                  self._r11_dasar(s, mk) + [("targetProfesi", s, tgt), ("kompetensiPendukung", tgt, k),
                                                            ("kurangKompetensi", s, k), ("mengajarkan", mk, k)],
                                  [("menempuh", s, mk), ("sangatSesuai", s, mk)], tahap=7)

    def _tahap8(self):                                                                 # R11c
        for s in self.students:
            tgt = self.kb.mahasiswa[s]["target"]
            if not tgt:
                continue
            for mk in self._rencana_layak(s):
                if not self.has("sangatSesuai", s, mk) and not self.has("cukupSesuai", s, mk):
                    self._add(("kurangSesuai", s, mk), "R11c",
                              self._r11_dasar(s, mk) + [("targetProfesi", s, tgt)],
                              [("menempuh", s, mk), ("sangatSesuai", s, mk), ("cukupSesuai", s, mk)], tahap=8)

    def run(self):
        self._tahap1(); self._tahap2(); self._tahap3(); self._tahap4(); self._tahap5()
        self._tahap6(); self._tahap7(); self._tahap8()
        return self

    # ------------------------------------------------------------ akses hasil
    def derived(self, pred, s=None):
        return sorted(f for f in self.facts if f[0] == pred and (s is None or f[1] == s))

    def jumlah_tembakan(self):
        c = defaultdict(int)
        for _, r, _ in self.firing_log:
            c[r] += 1
        return dict(sorted(c.items(), key=lambda x: (int(x[0][1:].rstrip('abc')), x[0])))
