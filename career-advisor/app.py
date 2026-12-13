"""
Antarmuka Streamlit Career Path Advisor Informatika ITS.

Jalankan:  streamlit run app.py
"""
import os

import pandas as pd
import streamlit as st

from advisor.engine import ATURAN, TAHAP
from advisor.kb_loader import load_kb
from advisor.queries import Advisor

HERE = os.path.dirname(os.path.abspath(__file__))
OWL = os.path.join(HERE, "kb", "career_advisor.owl")
IKON = {"boleh": "✅ Boleh diambil", "tidak_terpenuhi": "❌ Tidak terpenuhi", "tidak_diketahui": "❓ Tidak diketahui"}

st.set_page_config(page_title="Career Path Advisor Informatika ITS", layout="wide")


@st.cache_resource
def kb_dasar():
    return load_kb(OWL)


kb = kb_dasar()
st.title("Career Path Advisor Informatika ITS")
st.caption("Sistem berbasis pengetahuan: ontologi OWL + aturan R1–R11 (SWRL & rule engine Python bertingkat)")

# ------------------------------------------------------------------ sidebar: input
with st.sidebar:
    st.header("Input mahasiswa")
    mode = st.radio("Sumber data", ["Mahasiswa contoh", "Input manual"])
    profesi_opsi = {d["nama"]: pid for pid, d in kb.profesi.items()}

    if mode == "Mahasiswa contoh":
        daftar = list(kb.mahasiswa)
        awal = st.query_params.get("mhs", daftar[0])   # mis. ?mhs=M03 untuk demo
        sid = st.selectbox("Mahasiswa", daftar, index=daftar.index(awal) if awal in daftar else 0,
                           format_func=lambda s: f"{s} – {kb.mahasiswa[s]['nama']} ({kb.mahasiswa[s].get('prodi', 'TI')}, smt {kb.mahasiswa[s]['semester']})")
        info = kb.mahasiswa[sid]
        st.write(f"Target profesi: **{kb.nama(info['target']) if info['target'] else '—'}**")
    else:
        sid = "INPUT"
        nama = st.text_input("Nama", "Mahasiswa Baru")
        sem = st.number_input("Semester", 1, 14, 5)
        tgt_nama = st.selectbox("Target profesi", ["(belum memilih)"] + list(profesi_opsi))
        st.markdown("Riwayat mata kuliah: isi nilai angka; centang **Nilai kosong** jika sudah ditempuh "
                    "tetapi nilai belum keluar. Baris tanpa centang *Ditempuh* dianggap belum diambil.")
        base = pd.DataFrame([{"Kode": mk, "Kode resmi": d["kode"], "Mata kuliah": d["nama"], "Smt": d["semester"], "Jenis": d["jenis"],
                              "Ditempuh": False, "Nilai": None, "Nilai kosong": False}
                             for mk, d in sorted(kb.mata_kuliah.items(), key=lambda x: (x[1]["semester"], x[1]["nama"]))])
        ed = st.data_editor(base, hide_index=True, disabled=["Kode", "Kode resmi", "Mata kuliah", "Smt", "Jenis"], column_config={"Kode": None}, height=420)
        riwayat = {}
        for _, r in ed.iterrows():
            if r["Ditempuh"]:
                riwayat[r["Kode"]] = None if (r["Nilai kosong"] or pd.isna(r["Nilai"])) else float(r["Nilai"])
        kb.tambah_mahasiswa("INPUT", nama, int(sem), profesi_opsi.get(tgt_nama), riwayat)

info = kb.mahasiswa[sid]
target = info["target"]

# rencana mengambil mata kuliah pilihan (fakta rencanaAmbil, masukan untuk R11)
pilihan_opsi = [mk for mk, d in sorted(kb.mata_kuliah.items(), key=lambda x: (x[1]["semester"], x[1]["nama"]))
                if d["jenis"] == "pilihan"]
with st.sidebar:
    st.subheader("Rencana mata kuliah pilihan")
    rencana_pilih = st.multiselect("Mata kuliah pilihan yang ingin diambil", pilihan_opsi,
                                   default=[m for m in kb.rencana.get(sid, []) if m in pilihan_opsi],
                                   format_func=lambda m: f"{kb.mata_kuliah[m]['kode']} {kb.nama(m)} (smt {kb.mata_kuliah[m]['semester']})",
                                   key=f"rencana_{sid}")
adv = Advisor(kb, only=[sid], rencana={sid: rencana_pilih})

# ------------------------------------------------------------------ ringkasan
c1, c2, c3, c4 = st.columns(4)
c1.metric("Mahasiswa", info["nama"])
c2.metric("Mata kuliah ditempuh", len(adv.eng.derived("menempuh", sid)))
c3.metric("Kompetensi dimiliki", len(adv.eng.derived("memilikiKompetensi", sid)))
c4.metric("Nilai belum diinput", len(adv.cq8_data_kurang(sid)))

tab = st.tabs(["Kecocokan profesi (CQ2)", "Kesenjangan & rekomendasi (CQ3, CQ4, CQ7)",
               "Kelayakan mata kuliah (CQ5, CQ8)", "Kompetensi (CQ1)", "RMK relevan (CQ6)",
               "Rencana pilihan (CQ9)", "Aturan & jejak"])

with tab[0]:
    rows = adv.cq2_kecocokan(sid)
    df = pd.DataFrame([{"Profesi": kb.nama(r["profesi"]), "Rumpun": kb.profesi[r["profesi"]]["rmk"],
                        "Kecocokan spesifik (%)": r["persen_spesifik"],
                        "Kecocokan keseluruhan (%)": r["persen"],
                        "Bobot dimiliki": f"{r['dimiliki']}/{r['total']}"} for r in rows])
    st.dataframe(df, hide_index=True, width="stretch")
    st.caption("Kecocokan keseluruhan = bobot kompetensi dimiliki / bobot dibutuhkan (inti=2, pendukung=1), "
               "dihitung dengan SPARQL. Kecocokan spesifik hanya memakai kompetensi pembeda, yaitu yang "
               "tidak diberikan mata kuliah wajib, sehingga mencerminkan minat.")

with tab[1]:
    if not target:
        st.info("Mahasiswa belum memilih target profesi. Pilih target agar R9 dan R10 dapat berjalan.")
    else:
        st.subheader(f"Target: {kb.nama(target)}")
        gaps = adv.cq3_kesenjangan(sid)
        if not gaps:
            st.success("Semua kompetensi profesi target sudah dimiliki.")
        for g in gaps:
            catat = (f" — ❓ mungkin sudah dimiliki: nilai {', '.join(kb.nama(m) for m in g['nilai_kosong'])} belum diinput"
                     if g["nilai_kosong"] else "")
            st.write(f"- **{kb.nama(g['kompetensi'])}** ({g['jenis']}){catat}")
        st.subheader("Rekomendasi mata kuliah pilihan")
        rek = adv.cq4_rekomendasi(sid)
        if not rek:
            st.warning("Belum ada mata kuliah pilihan yang bisa direkomendasikan. Lihat tab Kelayakan "
                       "untuk prasyarat yang perlu diselesaikan lebih dulu.")
        for mk, menutup, skor in rek:
            d = kb.mata_kuliah[mk]
            with st.expander(f"{d['kode']} {d['nama']} (RMK {d['rmk']}, smt {d['semester']}) — menutup: "
                             f"{', '.join(kb.nama(k) for k in menutup)}"):
                st.code("\n".join(adv.jelaskan_rekomendasi(sid, mk)), language=None)

with tab[2]:
    urut = {"tidak_terpenuhi": 0, "tidak_diketahui": 1, "boleh": 2}
    lst = sorted(adv.kelayakan_semua_pilihan(sid), key=lambda x: urut[x["status"]])
    df = pd.DataFrame([{
        "Kode": kb.mata_kuliah[x["mk"]]["kode"], "Mata kuliah": kb.nama(x["mk"]), "RMK": kb.mata_kuliah[x["mk"]]["rmk"],
        "Status": IKON[x["status"]],
        "Alasan langsung": "; ".join(f"{r}: {kb.nama(z)} {t}" for r, z, t in x["alasan"]),
        "Akar penyebab": "; ".join(f"{kb.nama(z)} ({t})" for z, t in x["akar"]),
    } for x in lst])
    st.dataframe(df, hide_index=True, width="stretch")
    kosong = adv.cq8_data_kurang(sid)
    if kosong:
        st.info("Data yang perlu dilengkapi (CQ8): " + ", ".join(kb.nama(m) for m in kosong))
    st.subheader("Cek satu mata kuliah")
    pil = st.selectbox("Mata kuliah", list(kb.mata_kuliah), format_func=kb.nama)
    hasil = adv.cq5_kelayakan(sid, pil)
    st.write(IKON[hasil["status"]])
    for r, z, t in hasil["alasan"]:
        st.write(f"- {r}: prasyarat **{kb.nama(z)}** {t}")
    for z, t in hasil["akar"]:
        st.write(f"- Akar penyebab: **{kb.nama(z)}** — {t}")

with tab[3]:
    k = adv.cq1_kompetensi(sid)
    st.dataframe(pd.DataFrame([{"Kompetensi": kb.nama(x), "Dari mata kuliah": ", ".join(kb.nama(m) for m in asal)}
                               for x, asal in sorted(k.items())]), hide_index=True, width="stretch")

with tab[4]:
    p = st.selectbox("Profesi", list(kb.profesi), format_func=kb.nama,
                     index=list(kb.profesi).index(target) if target else 0)
    st.dataframe(pd.DataFrame([{"RMK": f"{r} – {kb.rmk[r]}", "Skor bobot": sk, "Kompetensi terkait": n}
                               for r, sk, n in adv.cq6_rmk(p)]), hide_index=True, width="stretch")

with tab[5]:
    if not target:
        st.info("Pilih target profesi agar rencana dapat dinilai (R11).")
    elif not rencana_pilih:
        st.info("Pilih mata kuliah pilihan yang ingin diambil pada panel kiri (Rencana mata kuliah pilihan).")
    else:
        ikon = {"sangat_sesuai": "🟢 Sangat sesuai", "cukup_sesuai": "🟡 Cukup sesuai", "kurang_sesuai": "🟠 Kurang sesuai",
                "belum_boleh": "❌ Belum boleh diambil", "tidak_diketahui": "❓ Tidak diketahui", "sudah_ditempuh": "Sudah ditempuh"}
        for h in adv.cq9_semua_rencana(sid):
            st.markdown(f"**{kb.mata_kuliah[h['mk']]['kode']} {kb.nama(h['mk'])}** — {ikon.get(h['status'], h['status'])}"
                        + (f" ({h['aturan']})" if h["aturan"] else ""))
            st.write(adv.saran_rencana(sid, h["mk"]))
            if h["aturan"]:
                with st.expander("Jejak penjelasan"):
                    st.code("\n".join(adv.cq7_jelaskan((
                        {"R11a": "sangatSesuai", "R11b": "cukupSesuai", "R11c": "kurangSesuai"}[h["aturan"]], sid, h["mk"]))),
                        language=None)
        st.caption("Ini saran berdasarkan kompetensi dan prasyarat pada knowledge base, bukan larangan. "
                   "Minat, jadwal, kuota kelas, dan batas SKS tidak dimodelkan, dan bobot kompetensi belum dikalibrasi.")

with tab[6]:
    st.write("Tahap eksekusi bertingkat:", " → ".join("{" + ", ".join(t) + "}" for t in TAHAP))
    st.write("R1–R4 juga tersimpan sebagai aturan SWRL di ontologi (diverifikasi dengan Pellet, lihat verify_swrl.py).")
    st.dataframe(pd.DataFrame([{"Aturan": r, "Bentuk": t} for r, t in ATURAN.items()]),
                 hide_index=True, width="stretch")
    st.write("Jumlah penurunan fakta per aturan untuk mahasiswa ini:", adv.eng.jumlah_tembakan())
