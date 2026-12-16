"""
Menjawab competency questions CQ1-CQ9 di atas hasil rule engine.

- CQ1, CQ3, CQ4, CQ5, CQ8 dibaca langsung dari fakta turunan R1-R11.
- CQ9 menilai rencana mengambil mata kuliah pilihan (R11a-R11c) dan menyusun saran.
- CQ2 dan CQ6 adalah agregasi, dihitung dengan SPARQL (rdflib) atas graf
  ontologi yang sudah ditambah fakta turunan (materialisasi).
- CQ7 (penjelasan) dibangun dari jejak aturan di Engine.trace.
"""
from functools import lru_cache

from rdflib import Graph, Namespace, URIRef

from advisor.engine import ATURAN, Engine

CA = Namespace("http://its.ac.id/informatika/career-advisor.owl#")
BOBOT = {"inti": 2, "pendukung": 1}


@lru_cache(maxsize=4)
def _graf_dasar(owl_path):
    g = Graph()
    g.parse(owl_path, format="xml")
    return g


class Advisor:
    def __init__(self, kb, only=None, rencana=None):
        self.kb = kb
        self.eng = Engine(kb, only=only, rencana=rencana).run()
        # materialisasi fakta turunan ke graf RDF untuk query SPARQL
        g = Graph()
        for t in _graf_dasar(kb.owl_path):
            g.add(t)
        for pred in ("memilikiKompetensi", "kurangKompetensi", "rekomendasiMK", "lulus"):
            for f in self.eng.derived(pred):
                g.add((CA[f[1]], CA[pred], CA[f[2]]))
        self.g = g

    # ================================================================ CQ1
    def cq1_kompetensi(self, s):
        """Kompetensi yang dimiliki + mata kuliah asalnya."""
        hasil = {}
        for f in self.eng.derived("memilikiKompetensi", s):
            k = f[2]
            asal = sorted({pos[0][2] for (_r, pos, _n) in self.eng.trace[f]})
            hasil[k] = asal
        return hasil

    # ================================================================ CQ2 (SPARQL)
    def cq2_kecocokan(self, s):
        q = """
        PREFIX ca: <http://its.ac.id/informatika/career-advisor.owl#>
        SELECT ?p (SUM(?w) AS ?total) (SUM(?dapat) AS ?dimiliki)
        WHERE {
          { ?p ca:kompetensiInti ?k . BIND(2 AS ?w) }
          UNION
          { ?p ca:kompetensiPendukung ?k . BIND(1 AS ?w) }
          OPTIONAL { ?m ca:memilikiKompetensi ?k . FILTER(?m = ?mhs) BIND(1 AS ?ada) }
          BIND(IF(BOUND(?ada), ?w, 0) AS ?dapat)
        }
        GROUP BY ?p
        """
        rows = self.g.query(q, initBindings={"mhs": CA[s]})
        dasar = self.kompetensi_dasar(self.kb.mahasiswa[s].get("prodi"))
        punya = {f[2] for f in self.eng.derived("memilikiKompetensi", s)}
        out = []
        for p, total, dimiliki in rows:
            pid = str(p).split("#")[1]
            pct = round(100 * int(dimiliki) / int(total), 1)
            # kecocokan spesifik: hanya kompetensi pembeda (tidak diberikan MK wajib di prodi mahasiswa)
            d = self.kb.profesi[pid]
            bob = [(k, BOBOT["inti"]) for k in d["inti"]] + [(k, BOBOT["pendukung"]) for k in d["pendukung"]]
            sp = [(k, w) for k, w in bob if k not in dasar]
            sp_tot = sum(w for _, w in sp)
            sp_pct = round(100 * sum(w for k, w in sp if k in punya) / sp_tot, 1) if sp_tot else None
            out.append({"profesi": pid, "persen": pct, "dimiliki": int(dimiliki), "total": int(total),
                        "persen_spesifik": sp_pct})
        # urut: kecocokan spesifik (pembeda minat) lalu kecocokan keseluruhan. Bila spesifik tidak
        # terdefinisi (semua kompetensi profesi diberikan MK wajib prodi), peringkat memakai keseluruhan.
        def kunci(x):
            sk = x["persen_spesifik"] if x["persen_spesifik"] is not None else x["persen"]
            return (-sk, -x["persen"], self.kb.nama(x["profesi"]))
        return sorted(out, key=kunci)

    def kompetensi_dasar(self, prodi=None):
        """Kompetensi yang diberikan mata kuliah wajib di prodi tersebut (dimiliki semua mahasiswa prodi itu)."""
        ids = self.kb.wajib_prodi.get(prodi or "TI")
        if ids is None:
            ids = {m for m, d in self.kb.mata_kuliah.items() if d["jenis"] == "wajib"}
        return {k for m in ids for k in self.kb.mata_kuliah[m]["mengajarkan"]}

    # ================================================================ CQ3
    def cq3_kesenjangan(self, s):
        p = self.kb.mahasiswa[s]["target"]
        if not p:
            return None
        inti = set(self.kb.profesi[p]["inti"])
        out = []
        for f in self.eng.derived("kurangKompetensi", s):
            k = f[2]
            # catatan CQ8: kompetensi bisa saja sudah dimiliki bila MK pengajarnya bernilai kosong
            kosong = [mk for mk in self.cq8_data_kurang(s) if k in self.kb.mata_kuliah[mk]["mengajarkan"]]
            out.append({"kompetensi": k, "jenis": "inti" if k in inti else "pendukung", "nilai_kosong": kosong})
        return sorted(out, key=lambda x: (x["jenis"] != "inti", x["kompetensi"]))

    # ================================================================ CQ4
    def cq4_rekomendasi(self, s):
        """Rekomendasi diurutkan menurut bobot kompetensi yang ditutup."""
        p = self.kb.mahasiswa[s]["target"]
        if not p:
            return []
        inti = set(self.kb.profesi[p]["inti"])
        out = []
        for f in self.eng.derived("rekomendasiMK", s):
            mk = f[2]
            menutup = sorted({pos[0][2] for (_r, pos, _n) in self.eng.trace[f]})
            skor = sum(BOBOT["inti"] if k in inti else BOBOT["pendukung"] for k in menutup)
            out.append((mk, menutup, skor))
        return sorted(out, key=lambda x: (-x[2], self.kb.mata_kuliah[x[0]]["semester"], x[0]))

    # ================================================================ CQ5 / CQ8
    def status(self, s, y):
        if self.eng.has("bolehAmbil", s, y):
            return "boleh"
        if self.eng.has("belumBolehAmbil", s, y):
            return "tidak_terpenuhi"
        return "tidak_diketahui"

    def cq5_kelayakan(self, s, y, _depth=0, _seen=None):
        """Status + alasan langsung + akar penyebab (penelusuran prasyarat berantai)."""
        _seen = _seen or set()
        st = self.status(s, y)
        alasan, akar = [], []
        if st == "tidak_terpenuhi":
            for r, pos, _neg in self.eng.trace[("belumBolehAmbil", s, y)]:
                z = pos[1][2]
                if r == "R5":
                    alasan.append((r, z, "belum ditempuh"))
                    # telusuri mengapa z sendiri belum bisa/sudah bisa diambil
                    if z not in _seen and _depth < 6:
                        _seen.add(z)
                        sub = self.cq5_kelayakan(s, z, _depth + 1, _seen)
                        if sub["status"] == "boleh":
                            akar.append((z, "belum ditempuh, sudah boleh diambil"))
                        elif sub["akar"]:
                            akar.extend(sub["akar"])
                        else:
                            akar.append((z, sub["status"]))
                else:  # R6
                    alasan.append((r, z, "ditempuh tetapi tidak lulus"))
                    akar.append((z, "tidak lulus, perlu diulang"))
        elif st == "tidak_diketahui":
            for r, pos, _neg in self.eng.trace[("tidakDiketahui", s, y)]:
                z = pos[1][2]
                alasan.append((r, z, "sudah ditempuh, nilai belum diinput"))
                akar.append((z, "lengkapi nilai"))
        # hilangkan duplikat dengan urutan tetap
        akar = list(dict.fromkeys(akar))
        return {"mk": y, "status": st, "alasan": alasan, "akar": akar}

    def kelayakan_semua_pilihan(self, s):
        prodi = self.kb.mahasiswa[s].get("prodi")
        return [self.cq5_kelayakan(s, mk) for mk in self.kb.mata_kuliah
                if self.kb.pilihan_bagi(prodi, mk) and not self.eng.has("menempuh", s, mk)]

    def cq8_data_kurang(self, s):
        """Mata kuliah yang sudah ditempuh tetapi nilainya belum diinput."""
        return sorted(f[2] for f in self.eng.derived("menempuh", s)
                      if not self.eng.has("adaDataNilai", s, f[2]))

    # ================================================================ CQ9
    LABEL_RENCANA = {"sangatSesuai": "sangat_sesuai", "cukupSesuai": "cukup_sesuai", "kurangSesuai": "kurang_sesuai"}

    def cq9_evaluasi_rencana(self, s, mk):
        """Menilai rencana mengambil satu mata kuliah pilihan terhadap target profesi (R11a-R11c).

        status: sangat_sesuai | cukup_sesuai | kurang_sesuai | belum_boleh | tidak_diketahui |
                sudah_ditempuh | bukan_pilihan | wajib_prodi | tanpa_target
        Bila kurang_sesuai, disertakan profesi yang justru dibantu mata kuliah itu (profesi_dibantu)
        dan alternatif dari R10 (alternatif). Saran, bukan larangan."""
        kb, eng = self.kb, self.eng
        info = kb.mahasiswa[s]
        tgt = info["target"]
        hasil = {"mk": mk, "status": None, "aturan": None, "menutup_inti": [], "menutup_pendukung": [],
                 "profesi_dibantu": [], "alternatif": [], "alasan": [], "semester": info["semester"]}
        if kb.mata_kuliah[mk]["jenis"] != "pilihan":
            hasil["status"] = "bukan_pilihan"
            return hasil
        if kb.wajib_di(info.get("prodi"), mk):
            hasil["status"] = "wajib_prodi"
            return hasil
        if eng.has("menempuh", s, mk):
            hasil["status"] = "sudah_ditempuh"
            return hasil
        if not tgt:
            hasil["status"] = "tanpa_target"
            return hasil
        if not eng.has("bolehAmbil", s, mk):
            sub = self.cq5_kelayakan(s, mk)
            hasil["status"] = "belum_boleh" if sub["status"] == "tidak_terpenuhi" else "tidak_diketahui"
            hasil["alasan"], hasil["akar"] = sub["alasan"], sub["akar"]
            return hasil
        for pred, label in self.LABEL_RENCANA.items():
            if eng.has(pred, s, mk):
                hasil["status"] = label
                hasil["aturan"] = {"sangatSesuai": "R11a", "cukupSesuai": "R11b", "kurangSesuai": "R11c"}[pred]
                break
        kurang = {f[2] for f in eng.derived("kurangKompetensi", s)}
        ajar = set(kb.mata_kuliah[mk]["mengajarkan"])
        inti, pend = set(kb.profesi[tgt]["inti"]), set(kb.profesi[tgt]["pendukung"])
        hasil["menutup_inti"] = sorted(ajar & kurang & inti)
        hasil["menutup_pendukung"] = sorted(ajar & kurang & pend - inti)
        if hasil["status"] == "kurang_sesuai":
            skor = []
            for p, d in kb.profesi.items():
                if p == tgt:
                    continue
                w = sum(BOBOT["inti"] if k in d["inti"] else BOBOT["pendukung"]
                        for k in ajar if k in d["inti"] or k in d["pendukung"])
                if w:
                    skor.append((p, w))
            hasil["profesi_dibantu"] = sorted(skor, key=lambda x: (-x[1], x[0]))[:3]
            hasil["alternatif"] = [(m, menutup, sk) for m, menutup, sk in self.cq4_rekomendasi(s)
                                   if m != mk][:3]
        return hasil

    def cq9_semua_rencana(self, s):
        return [self.cq9_evaluasi_rencana(s, mk) for mk in self.eng.rencana.get(s, [])]

    def saran_rencana(self, s, mk):
        """Kalimat saran untuk antarmuka dan demo (Bahasa Indonesia)."""
        h = self.cq9_evaluasi_rencana(s, mk)
        kb, tgt = self.kb, self.kb.mahasiswa[s]["target"]
        nm = kb.nama(mk)
        st = h["status"]
        if st == "sangat_sesuai":
            return (f"{nm} sangat sesuai dengan targetmu ({kb.nama(tgt)}): menutup kompetensi inti "
                    f"{', '.join(kb.nama(k) for k in h['menutup_inti'])}.")
        if st == "cukup_sesuai":
            return (f"{nm} cukup sesuai dengan targetmu ({kb.nama(tgt)}): hanya menutup kompetensi pendukung "
                    f"{', '.join(kb.nama(k) for k in h['menutup_pendukung'])}.")
        if st == "kurang_sesuai":
            msg = (f"{nm} kurang sesuai dengan targetmu ({kb.nama(tgt)}): tidak menutup satu pun kompetensi "
                   f"yang masih kurang.")
            if h["profesi_dibantu"]:
                msg += " Pilihan ini lebih relevan untuk " + ", ".join(kb.nama(p) for p, _ in h["profesi_dibantu"]) + "."
            if h["alternatif"]:
                msg += " Untuk targetmu, pertimbangkan " + ", ".join(kb.nama(m) for m, _, _ in h["alternatif"]) + "."
            if h["semester"] < 7:
                msg += " Catatan: pada semester awal hasil ini berupa arah, bukan vonis."
            return msg
        if st == "belum_boleh":
            return f"{nm} belum boleh diambil: " + "; ".join(f"{kb.nama(z)} {t}" for _r, z, t in h["alasan"]) + "."
        if st == "tidak_diketahui":
            return f"{nm}: kelayakan tidak diketahui karena nilai prasyarat belum diinput."
        if st == "sudah_ditempuh":
            return f"{nm} sudah ditempuh."
        if st == "tanpa_target":
            return "Pilih target profesi agar rencana dapat dinilai."
        if st == "wajib_prodi":
            return (f"{nm} adalah mata kuliah wajib di prodi {kb.mahasiswa[s].get('prodi')}, jadi pasti ditempuh "
                    f"dan tidak perlu direncanakan sebagai pilihan.")
        return f"{nm} bukan mata kuliah pilihan."

    # ================================================================ CQ6 (SPARQL)
    def cq6_rmk(self, p):
        q = """
        PREFIX ca: <http://its.ac.id/informatika/career-advisor.owl#>
        SELECT ?r (SUM(?w) AS ?skor) (COUNT(?k) AS ?jumlah)
        WHERE {
          SELECT DISTINCT ?r ?k ?w WHERE {
            { ?prof ca:kompetensiInti ?k . BIND(2 AS ?w) }
            UNION
            { ?prof ca:kompetensiPendukung ?k . BIND(1 AS ?w) }
            ?mk ca:mengajarkan ?k ; ca:bagianDariRMK ?r .
          }
        }
        GROUP BY ?r
        ORDER BY DESC(?skor)
        """
        rows = self.g.query(q, initBindings={"prof": CA[p]})
        return [(str(r).split("#")[1], int(sk), int(n)) for r, sk, n in rows]

    # ================================================================ CQ7
    def fmt(self, f):
        """Format fakta menjadi teks dengan nama yang mudah dibaca."""
        if f[0] == "≥":
            return f"{f[1]:g} ≥ batasLulus ({f[2]:g})"
        args = [self.kb.nama(a) if isinstance(a, str) else f"{a:g}" for a in f[1:]]
        return f"{f[0]}({', '.join(args)})"

    def cq7_jelaskan(self, f, depth=0, max_depth=3):
        """Mengembalikan daftar baris penjelasan (pohon) untuk fakta f."""
        pad = "    " * depth
        lines = []
        if f not in self.eng.trace:
            src = self.kb.sumber.get((f[1], f[0], f[2]), "") if len(f) == 3 else ""
            if not src and len(f) > 1:
                src = self.kb.sumber.get((f[1],), "")
            lines.append(f"{pad}• {self.fmt(f)}  [fakta dasar{'; sumber: ' + src if src else ''}]")
            return lines
        for r, pos, neg in self.eng.trace[f]:
            lines.append(f"{pad}• {self.fmt(f)}  ← {r}")
            if depth >= max_depth:
                continue
            for p in pos:
                if p[0] in ("Mahasiswa", "MataKuliah", "Pengambilan") or p[0] == "≥":
                    if p[0] == "≥":
                        lines.append(f"{pad}    • {self.fmt(p)}")
                    continue
                lines.extend(self.cq7_jelaskan(p, depth + 1, max_depth))
            for n in neg:
                lines.append(f"{pad}    • ¬{self.fmt(n)}  [tidak ada di knowledge base]")
        return lines

    def jelaskan_rekomendasi(self, s, mk):
        return self.cq7_jelaskan(("rekomendasiMK", s, mk))

    def aturan(self):
        return ATURAN
