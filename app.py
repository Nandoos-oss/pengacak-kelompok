import html
import math
import random
from io import StringIO

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Pengacak Kelompok Belajar", page_icon="🎓", layout="wide")

# ---------- Tampilan (CSS) ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }
.block-container { padding-top: 1.5rem; max-width: 1200px; }

.hero {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #db2777 100%);
    border-radius: 24px; padding: 38px 40px; color: #fff; margin-bottom: 24px;
    box-shadow: 0 12px 30px rgba(79,70,229,.35); position: relative; overflow: hidden;
}
.hero:after {
    content: "🎓"; position: absolute; right: 30px; top: 10px; font-size: 120px; opacity: .18;
}
.hero h1 { margin: 0; font-size: 2.1rem; font-weight: 800; color: #fff; }
.hero p { margin: 8px 0 0; font-size: 1.02rem; opacity: .92; color: #fff; }

.stat {
    background: #ffffff; border-radius: 18px; padding: 18px 20px; text-align: center;
    box-shadow: 0 4px 16px rgba(0,0,0,.08); border-top: 5px solid var(--c);
}
.stat .num { font-size: 2rem; font-weight: 800; color: var(--c); line-height: 1.1; }
.stat .lbl { font-size: .85rem; color: #555; font-weight: 500; }

.section-title { font-size: 1.35rem; font-weight: 700; margin: 26px 0 12px; }

.gcard {
    background: #ffffff; border-radius: 20px; overflow: hidden; margin-bottom: 20px;
    box-shadow: 0 6px 20px rgba(0,0,0,.10); transition: transform .2s, box-shadow .2s;
}
.gcard:hover { transform: translateY(-4px); box-shadow: 0 12px 28px rgba(0,0,0,.16); }
.ghead { padding: 14px 18px; color: #fff; display: flex; justify-content: space-between; align-items: center; }
.ghead .t { font-weight: 700; font-size: 1.1rem; }
.ghead .n { background: rgba(255,255,255,.25); border-radius: 999px; padding: 3px 12px; font-size: .8rem; font-weight: 600; }
.gbody { padding: 10px 14px 14px; }
.member {
    display: flex; align-items: center; gap: 10px; padding: 8px 10px; margin: 6px 0;
    background: #f6f7fb; border-radius: 12px; color: #1f2937; font-weight: 500; font-size: .95rem;
}
.member .no {
    width: 26px; height: 26px; border-radius: 50%; color: #fff; font-size: .75rem; font-weight: 700;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0; background: var(--c);
}
.member.ketua { background: #fff7e0; border: 1.5px solid #f5c542; }
.badge {
    margin-left: auto; background: #f5c542; color: #5a4300; font-size: .7rem; font-weight: 700;
    padding: 2px 9px; border-radius: 999px; white-space: nowrap;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4f46e5, #db2777); border: none; color: #fff;
    border-radius: 14px; padding: .7rem 1.4rem; font-weight: 700; font-size: 1.05rem;
    box-shadow: 0 6px 16px rgba(124,58,237,.4); width: 100%;
}
div.stButton > button[kind="primary"]:hover { filter: brightness(1.1); transform: translateY(-1px); }
.footer { text-align: center; color: #888; font-size: .85rem; margin-top: 40px; }
</style>
""",
    unsafe_allow_html=True,
)

WARNA = [
    ("#4f46e5", "#7c3aed"), ("#0ea5e9", "#2563eb"), ("#10b981", "#059669"), ("#f59e0b", "#ea580c"),
    ("#ec4899", "#db2777"), ("#8b5cf6", "#6d28d9"), ("#14b8a6", "#0d9488"), ("#ef4444", "#dc2626"),
]


# ---------- Fungsi bantu ----------
def bersihkan_nama(teks):
    hasil, terlihat = [], set()
    for baris in teks.splitlines():
        nama = baris.strip()
        if nama and nama.lower() not in terlihat:
            terlihat.add(nama.lower())
            hasil.append(nama)
    return hasil


def bagi_kelompok(nama_list, jumlah_kelompok, seed=None):
    rng = random.Random(seed)
    acak = nama_list[:]
    rng.shuffle(acak)
    kelompok = [[] for _ in range(jumlah_kelompok)]
    for i, nama in enumerate(acak):
        kelompok[i % jumlah_kelompok].append(nama)
    ketua = [rng.choice(k) if k else None for k in kelompok]
    return kelompok, ketua


def kartu_html(i, anggota, ketua, tampil_ketua):
    c1, c2 = WARNA[i % len(WARNA)]
    baris = ""
    for no, nama in enumerate(anggota, 1):
        is_ketua = tampil_ketua and nama == ketua
        badge = '<span class="badge">👑 Ketua</span>' if is_ketua else ""
        kelas = "member ketua" if is_ketua else "member"
        baris += f'<div class="{kelas}"><span class="no">{no}</span>{html.escape(nama)}{badge}</div>'
    return f"""
    <div class="gcard" style="--c:{c1}">
      <div class="ghead" style="background:linear-gradient(135deg,{c1},{c2})">
        <span class="t">Kelompok {i + 1}</span><span class="n">{len(anggota)} anggota</span>
      </div>
      <div class="gbody">{baris}</div>
    </div>"""


# ---------- Header ----------
st.markdown(
    """
<div class="hero">
  <h1>Pengacak Kelompok Belajar</h1>
  <p>Bagi mahasiswa ke dalam kelompok secara adil, cepat, dan otomatis dari daftar nama.</p>
</div>
""",
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
st.sidebar.markdown("## ⚙️ Pengaturan")
sumber = st.sidebar.radio("Sumber daftar nama", ["Ketik manual", "Upload file (.txt / .csv)"])

nama_list = []
if sumber == "Ketik manual":
    contoh = "Andi\nBudi\nCitra\nDewi\nEka\nFajar\nGita\nHadi\nIndah\nJoko"
    teks = st.text_area("📝 Daftar nama (satu nama per baris)", value=contoh, height=230)
    nama_list = bersihkan_nama(teks)
else:
    file = st.file_uploader("📂 Upload file daftar nama", type=["txt", "csv"])
    if file is not None:
        isi = file.getvalue().decode("utf-8", errors="ignore")
        if file.name.lower().endswith(".csv"):
            try:
                df_in = pd.read_csv(StringIO(isi))
                kolom = st.selectbox("Pilih kolom yang berisi nama", df_in.columns)
                nama_list = bersihkan_nama("\n".join(df_in[kolom].dropna().astype(str)))
            except Exception as e:
                st.error(f"Gagal membaca CSV: {e}")
        else:
            nama_list = bersihkan_nama(isi)

total = len(nama_list)

if total < 2:
    st.warning("Masukkan minimal 2 nama untuk mulai membagi kelompok.")
else:
    mode = st.sidebar.radio("Cara pembagian", ["Jumlah kelompok", "Anggota per kelompok"])
    if mode == "Jumlah kelompok":
        jumlah_kelompok = int(st.sidebar.number_input("Jumlah kelompok", 1, total, min(3, total), 1))
    else:
        per = int(st.sidebar.number_input("Anggota per kelompok", 1, total, min(4, total), 1))
        jumlah_kelompok = math.ceil(total / per)

    pakai_ketua = st.sidebar.checkbox("👑 Tentukan ketua secara acak", value=True)
    pakai_seed = st.sidebar.checkbox("🔒 Kunci hasil acak (seed)")
    seed = None
    if pakai_seed:
        seed = int(st.sidebar.number_input("Nilai seed", value=42, step=1))
        st.sidebar.caption("Seed yang sama menghasilkan pembagian yang sama.")

    # Kartu statistik
    ukuran_min = total // jumlah_kelompok
    ukuran_max = math.ceil(total / jumlah_kelompok)
    ukuran = str(ukuran_min) if ukuran_min == ukuran_max else f"{ukuran_min}–{ukuran_max}"
    s1, s2, s3 = st.columns(3)
    for kol, angka, label, warna in [
        (s1, total, "Total Mahasiswa", "#4f46e5"),
        (s2, jumlah_kelompok, "Jumlah Kelompok", "#db2777"),
        (s3, ukuran, "Anggota / Kelompok", "#10b981"),
    ]:
        kol.markdown(
            f'<div class="stat" style="--c:{warna}"><div class="num">{angka}</div>'
            f'<div class="lbl">{label}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    if st.button("🎲 Acak Kelompok Sekarang", type="primary"):
        kel, ket = bagi_kelompok(nama_list, jumlah_kelompok, seed)
        st.session_state["hasil"] = kel
        st.session_state["ketua"] = ket
        st.session_state["pakai_ketua"] = pakai_ketua
        st.balloons()

    # ---------- Hasil ----------
    if "hasil" in st.session_state:
        hasil = st.session_state["hasil"]
        ketua_list = st.session_state["ketua"]
        tampil_ketua = st.session_state["pakai_ketua"]

        st.markdown('<div class="section-title">📋 Hasil Pembagian Kelompok</div>', unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🃏 Tampilan Kartu", "📊 Tabel & Download"])

        with tab1:
            per_baris = 3
            for mulai in range(0, len(hasil), per_baris):
                cols = st.columns(per_baris)
                for j in range(per_baris):
                    idx = mulai + j
                    if idx < len(hasil):
                        cols[j].markdown(
                            kartu_html(idx, hasil[idx], ketua_list[idx], tampil_ketua),
                            unsafe_allow_html=True,
                        )

        with tab2:
            rows = []
            for i, anggota in enumerate(hasil):
                for nama in anggota:
                    rows.append({
                        "Kelompok": f"Kelompok {i + 1}",
                        "Nama": nama,
                        "Peran": "Ketua" if tampil_ketua and nama == ketua_list[i] else "Anggota",
                    })
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "⬇️ Download hasil (CSV)",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="hasil_kelompok.csv",
                mime="text/csv",
            )

st.markdown(
    '<div class="footer">Tugas PTI 12 • No. 26 • Aplikasi Pengacak Kelompok Belajar Mahasiswa</div>',
    unsafe_allow_html=True,
)
