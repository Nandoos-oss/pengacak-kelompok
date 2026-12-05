import base64
import html
import math
import random
from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Pengacak Kelompok - Universitas Jayabaya", page_icon="🎓", layout="wide")

# ---------- Maskot ----------
# Maskot chibi bawaan (SVG buatan sendiri). Jika Anda punya gambar maskot resmi,
# simpan di folder yang sama dengan nama mascot.png (atau .jpg/.webp) dan otomatis dipakai.
MASCOT_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 245" width="200" height="245">
<ellipse cx="100" cy="232" rx="56" ry="8" fill="#000" opacity=".15"/>
<polygon points="22,48 25,56 33,58 25,61 22,69 19,61 11,58 19,56" fill="#fbbf24"/>
<polygon points="178,70 180,76 186,78 180,80 178,86 176,80 170,78 176,76" fill="#f472b6"/>
<polygon points="170,30 172,35 177,37 172,39 170,44 168,39 163,37 168,35" fill="#60a5fa"/>
<ellipse cx="82" cy="224" rx="17" ry="8" fill="#1f2937"/>
<ellipse cx="118" cy="224" rx="17" ry="8" fill="#1f2937"/>
<rect x="63" y="150" width="74" height="72" rx="28" fill="#1d4ed8"/>
<path d="M68 160 L132 208" stroke="#fbbf24" stroke-width="9" stroke-linecap="round" opacity=".95"/>
<circle cx="100" cy="172" r="4" fill="#fbbf24"/>
<circle cx="100" cy="190" r="4" fill="#fbbf24"/>
<ellipse cx="60" cy="186" rx="12" ry="17" fill="#1d4ed8" transform="rotate(12 60 186)"/>
<circle cx="55" cy="201" r="9" fill="#ffe0bd"/>
<ellipse cx="140" cy="184" rx="12" ry="17" fill="#1d4ed8" transform="rotate(-25 140 184)"/>
<rect x="128" y="176" width="38" height="28" rx="4" fill="#ef4444" transform="rotate(-8 147 190)"/>
<rect x="132" y="180" width="30" height="20" rx="2" fill="#fff" transform="rotate(-8 147 190)"/>
<path d="M147 181 L147 199" stroke="#cbd5e1" stroke-width="2" transform="rotate(-8 147 190)"/>
<circle cx="134" cy="200" r="9" fill="#ffe0bd"/>
<ellipse cx="100" cy="95" rx="64" ry="58" fill="#ffe0bd" stroke="#e8b98a" stroke-width="2"/>
<path d="M36 96 Q34 36 100 34 Q166 36 164 96 Q154 64 100 62 Q46 64 36 96 Z" fill="#2b1b17"/>
<path d="M36 96 Q30 112 40 126 Q42 108 48 98 Z" fill="#2b1b17"/>
<path d="M164 96 Q170 112 160 126 Q158 108 152 98 Z" fill="#2b1b17"/>
<path d="M66 54 L72 20 L88 38 L100 10 L112 38 L128 20 L134 54 Z" fill="#fbbf24" stroke="#b45309" stroke-width="2" stroke-linejoin="round"/>
<rect x="64" y="48" width="72" height="12" rx="5" fill="#f59e0b" stroke="#b45309" stroke-width="2"/>
<circle cx="100" cy="28" r="4.5" fill="#ef4444"/>
<circle cx="80" cy="54" r="3.5" fill="#3b82f6"/>
<circle cx="100" cy="54" r="3.5" fill="#ef4444"/>
<circle cx="120" cy="54" r="3.5" fill="#3b82f6"/>
<ellipse cx="74" cy="100" rx="12" ry="15" fill="#2b1b17"/>
<ellipse cx="126" cy="100" rx="12" ry="15" fill="#2b1b17"/>
<circle cx="79" cy="93" r="5" fill="#fff"/>
<circle cx="131" cy="93" r="5" fill="#fff"/>
<circle cx="70" cy="106" r="2.3" fill="#fff"/>
<circle cx="122" cy="106" r="2.3" fill="#fff"/>
<ellipse cx="54" cy="120" rx="10" ry="6" fill="#ff8fa3" opacity=".65"/>
<ellipse cx="146" cy="120" rx="10" ry="6" fill="#ff8fa3" opacity=".65"/>
<path d="M88 122 Q100 138 112 122 Z" fill="#7f1d1d"/>
<ellipse cx="100" cy="130" rx="6" ry="3.5" fill="#fb7185"/>
</svg>"""


def muat_maskot():
    folder = Path(__file__).parent
    for nama, mime in [("mascot.png", "image/png"), ("mascot.jpg", "image/jpeg"),
                       ("mascot.jpeg", "image/jpeg"), ("mascot.webp", "image/webp")]:
        f = folder / nama
        if f.exists():
            return f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
    return "data:image/svg+xml;base64," + base64.b64encode(MASCOT_SVG.encode()).decode()


MASKOT = muat_maskot()

# ---------- Tampilan (CSS) ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }
.stApp { background: linear-gradient(180deg, #eef2ff 0%, #fdf2f8 55%, #fff7ed 100%); }
.block-container { padding-top: 1.2rem; max-width: 1200px; }

@keyframes floaty { 0%,100% { transform: translateY(0) rotate(-2deg); } 50% { transform: translateY(-14px) rotate(2deg); } }
@keyframes pop { 0% { transform: scale(.85); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }
@keyframes shine { 0% { background-position: 0% 50%; } 100% { background-position: 200% 50%; } }

.hero {
    background: linear-gradient(120deg, #1e3a8a, #4f46e5, #7c3aed, #db2777, #4f46e5);
    background-size: 250% 250%; animation: shine 12s linear infinite;
    border-radius: 28px; padding: 30px 40px; color: #fff; margin-bottom: 26px;
    box-shadow: 0 14px 34px rgba(79,70,229,.38); position: relative; overflow: hidden;
    display: flex; align-items: center; justify-content: space-between; gap: 20px; flex-wrap: wrap;
}
.hero:before { content: ""; position: absolute; width: 260px; height: 260px; border-radius: 50%;
    background: rgba(255,255,255,.10); right: -60px; top: -90px; }
.hero:after { content: ""; position: absolute; width: 180px; height: 180px; border-radius: 50%;
    background: rgba(255,255,255,.08); left: 38%; bottom: -100px; }
.hero .txt { position: relative; z-index: 2; flex: 1 1 340px; }
.hero .chip { display: inline-block; background: rgba(255,255,255,.2); border: 1px solid rgba(255,255,255,.4);
    padding: 4px 14px; border-radius: 999px; font-size: .8rem; font-weight: 600; letter-spacing: .5px; margin-bottom: 12px; color: #fff; }
.hero h1 { margin: 0; font-size: 2.3rem; font-weight: 800; line-height: 1.15; color: #fff; }
.hero p { margin: 10px 0 0; font-size: 1rem; opacity: .95; color: #fff; }
.hero .mascot-wrap { position: relative; z-index: 2; display: flex; align-items: flex-end; gap: 6px; }
.hero img.mascot { height: 210px; animation: floaty 3.2s ease-in-out infinite; filter: drop-shadow(0 10px 14px rgba(0,0,0,.3)); }
.bubble { background: #fff; color: #1e293b; padding: 10px 16px; border-radius: 18px 18px 18px 4px;
    font-weight: 600; font-size: .85rem; max-width: 170px; margin-bottom: 120px;
    box-shadow: 0 6px 16px rgba(0,0,0,.2); animation: pop .6s ease both; }

.stat { background: #fff; border-radius: 20px; padding: 18px 20px; text-align: center;
    box-shadow: 0 6px 18px rgba(0,0,0,.08); border-top: 6px solid var(--c); animation: pop .5s ease both; }
.stat .ic { font-size: 1.5rem; }
.stat .num { font-size: 2.1rem; font-weight: 800; color: var(--c); line-height: 1.1; }
.stat .lbl { font-size: .85rem; color: #555; font-weight: 500; }

.section-title { font-size: 1.4rem; font-weight: 800; margin: 28px 0 6px; color: #1e1b4b; }
.result-banner { display: flex; align-items: center; gap: 14px; background: #fff; border-radius: 20px;
    padding: 10px 20px; margin: 10px 0 18px; box-shadow: 0 6px 18px rgba(0,0,0,.08); border-left: 6px solid #10b981; animation: pop .5s ease both; }
.result-banner img { height: 70px; }
.result-banner .m { color: #1e293b; font-weight: 600; }
.result-banner .s { color: #64748b; font-size: .85rem; font-weight: 400; }

.gcard { background: #fff; border-radius: 22px; overflow: hidden; margin-bottom: 20px;
    box-shadow: 0 8px 22px rgba(0,0,0,.10); transition: transform .25s, box-shadow .25s; animation: pop .5s ease both; }
.gcard:hover { transform: translateY(-6px) scale(1.01); box-shadow: 0 16px 32px rgba(0,0,0,.18); }
.ghead { padding: 14px 18px; color: #fff; display: flex; justify-content: space-between; align-items: center; }
.ghead .t { font-weight: 800; font-size: 1.1rem; }
.ghead .n { background: rgba(255,255,255,.25); border-radius: 999px; padding: 3px 12px; font-size: .8rem; font-weight: 600; }
.gbody { padding: 10px 14px 14px; }
.member { display: flex; align-items: center; gap: 10px; padding: 8px 10px; margin: 6px 0;
    background: #f6f7fb; border-radius: 12px; color: #1f2937; font-weight: 500; font-size: .95rem; }
.member .no { width: 26px; height: 26px; border-radius: 50%; color: #fff; font-size: .75rem; font-weight: 700;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0; background: var(--c); }
.member.ketua { background: #fff7e0; border: 1.5px solid #f5c542; }
.badge { margin-left: auto; background: #f5c542; color: #5a4300; font-size: .7rem; font-weight: 700;
    padding: 2px 9px; border-radius: 999px; white-space: nowrap; }

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4f46e5, #db2777); border: none; color: #fff;
    border-radius: 16px; padding: .8rem 1.4rem; font-weight: 800; font-size: 1.1rem;
    box-shadow: 0 8px 20px rgba(124,58,237,.45); width: 100%; transition: all .2s; }
div.stButton > button[kind="primary"]:hover { filter: brightness(1.12); transform: translateY(-2px); }
.side-mascot { text-align: center; margin-bottom: 6px; }
.side-mascot img { height: 110px; animation: floaty 3.2s ease-in-out infinite; }
.side-mascot div { font-weight: 700; color: #4f46e5; font-size: .9rem; }
.footer { text-align: center; color: #64748b; font-size: .85rem; margin-top: 40px; padding-bottom: 10px; }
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
    return (
        f'<div class="gcard" style="--c:{c1}; animation-delay:{i * 0.08}s">'
        f'<div class="ghead" style="background:linear-gradient(135deg,{c1},{c2})">'
        f'<span class="t">Kelompok {i + 1}</span><span class="n">{len(anggota)} anggota</span></div>'
        f'<div class="gbody">{baris}</div></div>'
    )


# ---------- Header ----------
st.markdown(
    f'<div class="hero"><div class="txt">'
    f'<span class="chip">🎓 UNIVERSITAS JAYABAYA</span>'
    f'<h1>Pengacak Kelompok<br>Belajar Mahasiswa</h1>'
    f'<p>Bagi mahasiswa ke dalam kelompok secara adil, cepat, dan otomatis dari daftar nama.</p></div>'
    f'<div class="mascot-wrap"><div class="bubble">Halo! Yuk bagi kelompok bareng aku! 🎉</div>'
    f'<img class="mascot" src="{MASKOT}" alt="Maskot"></div></div>',
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
st.sidebar.markdown(
    f'<div class="side-mascot"><img src="{MASKOT}" alt="Maskot"><div>Maskot Jayabaya</div></div>',
    unsafe_allow_html=True,
)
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

    ukuran_min = total // jumlah_kelompok
    ukuran_max = math.ceil(total / jumlah_kelompok)
    ukuran = str(ukuran_min) if ukuran_min == ukuran_max else f"{ukuran_min}–{ukuran_max}"
    s1, s2, s3 = st.columns(3)
    for kol, ikon, angka, label, warna in [
        (s1, "🧑‍🎓", total, "Total Mahasiswa", "#4f46e5"),
        (s2, "👥", jumlah_kelompok, "Jumlah Kelompok", "#db2777"),
        (s3, "📚", ukuran, "Anggota / Kelompok", "#10b981"),
    ]:
        kol.markdown(
            f'<div class="stat" style="--c:{warna}"><div class="ic">{ikon}</div>'
            f'<div class="num">{angka}</div><div class="lbl">{label}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    if st.button("🎲 Acak Kelompok Sekarang", type="primary"):
        kel, ket = bagi_kelompok(nama_list, jumlah_kelompok, seed)
        st.session_state["hasil"] = kel
        st.session_state["ketua"] = ket
        st.session_state["pakai_ketua"] = pakai_ketua
        st.balloons()

    if "hasil" in st.session_state:
        hasil = st.session_state["hasil"]
        ketua_list = st.session_state["ketua"]
        tampil_ketua = st.session_state["pakai_ketua"]

        st.markdown('<div class="section-title">📋 Hasil Pembagian Kelompok</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="result-banner"><img src="{MASKOT}" alt="Maskot"><div class="m">'
            f'Yeay, kelompok sudah jadi! 🎉<div class="s">{sum(len(k) for k in hasil)} mahasiswa '
            f'terbagi ke {len(hasil)} kelompok. Semangat belajar bareng!</div></div></div>',
            unsafe_allow_html=True,
        )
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
    '<div class="footer">Tugas PTI 12 • No. 26 • Aplikasi Pengacak Kelompok Belajar Mahasiswa • Universitas Jayabaya</div>',
    unsafe_allow_html=True,
)
