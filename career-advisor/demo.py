"""
Demo lima skenario inferensi (Subbab 5.3 proposal) di terminal.

Jalankan:  python demo.py
"""
import os

from advisor.kb_loader import load_kb
from advisor.queries import Advisor

HERE = os.path.dirname(os.path.abspath(__file__))
kb = load_kb(os.path.join(HERE, "kb", "career_advisor.owl"))
adv = Advisor(kb)
N = kb.nama
ST = {"boleh": "BOLEH DIAMBIL", "tidak_terpenuhi": "TIDAK TERPENUHI", "tidak_diketahui": "TIDAK DIKETAHUI"}


def judul(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


judul("SKENARIO 1 — Kecocokan profesi (R3, R4, query CQ2)  |  M01 Andi")
for r in adv.cq2_kecocokan("M01")[:4]:
    print(f"  {N(r['profesi']):28s} spesifik {r['persen_spesifik']:5.1f}%   keseluruhan {r['persen']:5.1f}%")
print("  Kompetensi dari mata kuliah pilihan:",
      ", ".join(N(k) for k, asal in adv.cq1_kompetensi("M01").items() if any(kb.mata_kuliah[m]['jenis'] == 'pilihan' for m in asal)))

judul("SKENARIO 2 — Kesenjangan & rekomendasi (R9, R10)  |  M02 Bunga → Cyber Security Engineer")
for g in adv.cq3_kesenjangan("M02"):
    print(f"  kurang: {N(g['kompetensi'])} ({g['jenis']})")
for mk, menutup, skor in adv.cq4_rekomendasi("M02"):
    print(f"  rekomendasi: {N(mk)} [RMK {kb.mata_kuliah[mk]['rmk']}] menutup {', '.join(N(k) for k in menutup)}")
print("\n  Jejak penjelasan (CQ7) untuk rekomendasi pertama:")
print("\n".join("  " + l for l in adv.jelaskan_rekomendasi("M02", adv.cq4_rekomendasi("M02")[0][0])))

judul("SKENARIO 3 — Prasyarat berantai (R5, R6)  |  M03 Citra, Sistem Operasi tidak lulus")
for mk in ["MK_KeamananJaringan", "MK_JaringanKomputer", "MK_KeamananAplikasi"]:
    h = adv.cq5_kelayakan("M03", mk)
    print(f"  {N(mk):34s} {ST[h['status']]}")
    for r, z, t in h["alasan"]:
        print(f"      {r}: prasyarat {N(z)} {t}")
    for z, t in h["akar"]:
        print(f"      akar penyebab: {N(z)} — {t}")

judul("SKENARIO 4 — Data tidak lengkap (R7)  |  M04 Dimas, nilai Pembelajaran Mesin kosong")
for mk in ["MK_DataMining", "MK_DeepLearning"]:
    h = adv.cq5_kelayakan("M04", mk)
    print(f"  {N(mk)}: {ST[h['status']]}")
    for r, z, t in h["alasan"]:
        print(f"      {r}: prasyarat {N(z)} {t}")
print("  Data yang perlu dilengkapi (CQ8):", ", ".join(N(m) for m in adv.cq8_data_kurang("M04")))
print("\n  Pembanding M13 Maya (Struktur Data tidak lulus):")
h = adv.cq5_kelayakan("M13", "MK_PAA")
print(f"  Perancangan dan Analisis Algoritma: {ST[h['status']]}  (prasyarat gagal)")

judul("SKENARIO 5 — Rencana mata kuliah pilihan (R11)  |  M12 Lukman (semester 4, target Backend) dan M03 Citra")
for s_, mk in [("M12", "MK_PemrogramanAntarmuka"), ("M12", "MK_GameEngine"), ("M03", "MK_KeamananJaringan")]:
    print(f"  {s_}: {adv.saran_rencana(s_, mk)}")

judul("RINGKASAN INFERENSI SELURUH KNOWLEDGE BASE")
print("  Penurunan fakta per aturan:", adv.eng.jumlah_tembakan())
