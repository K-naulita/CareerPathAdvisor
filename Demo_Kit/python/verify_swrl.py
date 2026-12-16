"""
Tahap 1 dengan reasoner OWL: menjalankan aturan SWRL R1-R4 memakai Pellet
(lewat Owlready2), lalu membandingkan hasilnya dengan rule engine Python.

Tujuannya membuktikan bahwa R1-R4 benar-benar berjalan sebagai SWRL, dan
bahwa implementasi Python tahap 1 menghasilkan fakta yang sama persis.

Jalankan:  python verify_swrl.py      (butuh Java untuk Pellet)
"""
import os

from owlready2 import get_ontology, sync_reasoner_pellet

from advisor.engine import Engine
from advisor.kb_loader import load_kb

HERE = os.path.dirname(os.path.abspath(__file__))
OWL = os.path.join(HERE, "kb", "career_advisor.owl")


def pellet_facts():
    onto = get_ontology("file://" + OWL).load()
    with onto:
        sync_reasoner_pellet(infer_property_values=True, infer_data_property_values=True, debug=0)
    out = {}
    for prop in ["menempuh", "adaDataNilai", "lulus", "memilikiKompetensi"]:
        p = onto[prop]
        out[prop] = {(s.name, o.name) for s, o in p.get_relations()}
    return out


def python_facts():
    kb = load_kb(OWL)
    eng = Engine(kb)
    eng.run()
    out = {}
    for prop in ["menempuh", "adaDataNilai", "lulus", "memilikiKompetensi"]:
        out[prop] = {f[1:] for f in eng.facts if f[0] == prop}
    return out


if __name__ == "__main__":
    pel = pellet_facts()
    py = python_facts()
    ok = True
    for prop in pel:
        same = pel[prop] == py[prop]
        ok &= same
        print(f"{prop:20s} Pellet={len(pel[prop]):4d}  Python={len(py[prop]):4d}  {'SAMA' if same else 'BERBEDA'}")
        if not same:
            print("   hanya Pellet:", sorted(pel[prop] - py[prop])[:5])
            print("   hanya Python:", sorted(py[prop] - pel[prop])[:5])
    print("\nHASIL:", "R1-R4 SWRL konsisten dengan rule engine Python" if ok else "ADA PERBEDAAN")
