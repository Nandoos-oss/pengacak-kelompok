import base64
import html
import math
import random
from datetime import date
from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st

# ====== DATA MAHASISWA ======
NAMA_MAHASISWA = "Ananda Putra Dendra"
NIM = "2026745720081"
# ============================

st.set_page_config(
    page_title="Pengacak Kelompok | Universitas Jayabaya",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Maskot "Jabi" & lambang ----------
# Maskot dibuat orisinal mengikuti warna logo (oranye, hitam, merah, api obor).
# Jika punya gambar resmi: simpan sebagai mascot.png (maskot) atau logo.png (lambang)
# di folder yang sama dengan app.py, otomatis dipakai.
MASCOT_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 245" width="200" height="245">
<ellipse cx="100" cy="232" rx="56" ry="8" fill="#000" opacity=".15"/>
<polygon points="20,70 23,78 31,80 23,83 20,91 17,83 9,80 17,78" fill="#F9A826"/>
<polygon points="182,118 184,124 190,126 184,128 182,134 180,128 174,126 180,124" fill="#D62828"/>
<ellipse cx="82" cy="224" rx="17" ry="8" fill="#111"/>
<ellipse cx="118" cy="224" rx="17" ry="8" fill="#111"/>
<rect x="63" y="150" width="74" height="72" rx="28" fill="#141414"/>
<path d="M132 158 L70 208" stroke="#F9A826" stroke-width="10" stroke-linecap="round"/>
<ellipse cx="60" cy="186" rx="12" ry="17" fill="#141414" transform="rotate(12 60 186)"/>
<circle cx="55" cy="201" r="9" fill="#ffe0bd"/>
<circle cx="80" cy="172" r="14" fill="#F9A826" stroke="#111" stroke-width="2"/>
<circle cx="80" cy="172" r="10" fill="#fff"/>
<path transform="translate(74.5,164) scale(.55)" d="M10 0 C14 6 18 10 16 17 C15 21 12 24 10 24 C7 24 4 21 4 17 C4 13 7 11 8 7 C9 9 9 10 10 11 C11 8 10 4 10 0 Z" fill="#D62828"/>
<path transform="translate(77,170) scale(.3)" d="M10 0 C14 6 18 10 16 17 C15 21 12 24 10 24 C7 24 4 21 4 17 C4 13 7 11 8 7 C9 9 9 10 10 11 C11 8 10 4 10 0 Z" fill="#F9A826"/>
<ellipse cx="140" cy="184" rx="12" ry="17" fill="#141414" transform="rotate(-25 140 184)"/>
<g transform="rotate(-38 142 196)"><rect x="118" y="189" width="48" height="14" rx="7" fill="#fff" stroke="#d6d6d6" stroke-width="1.5"/><rect x="138" y="189" width="7" height="14" fill="#D62828"/></g>
<circle cx="134" cy="200" r="9" fill="#ffe0bd"/>
<ellipse cx="100" cy="97" rx="64" ry="56" fill="#ffe0bd" stroke="#e8b98a" stroke-width="2"/>
<path d="M36 98 Q34 40 100 38 Q166 40 164 98 Q154 70 100 68 Q46 70 36 98 Z" fill="#111"/>
<path d="M36 98 Q30 114 40 128 Q42 110 48 100 Z" fill="#111"/>
<path d="M164 98 Q170 114 160 128 Q158 110 152 100 Z" fill="#111"/>
<path d="M68 56 L68 70 Q100 84 132 70 L132 56 Z" fill="#111"/>
<polygon points="30,50 100,24 170,50 100,74" fill="#F9A826" stroke="#111" stroke-width="3" stroke-linejoin="round"/>
<circle cx="100" cy="49" r="5" fill="#111"/>
<path d="M100 49 L156 56 L156 84" stroke="#111" stroke-width="2.5" fill="none" stroke-linecap="round"/>
<path d="M151 82 L161 82 L162 98 L150 98 Z" fill="#F9A826" stroke="#111" stroke-width="1.8" stroke-linejoin="round"/>
<ellipse cx="74" cy="104" rx="12" ry="15" fill="#111"/>
<ellipse cx="126" cy="104" rx="12" ry="15" fill="#111"/>
<circle cx="79" cy="97" r="5" fill="#fff"/>
<circle cx="131" cy="97" r="5" fill="#fff"/>
<circle cx="70" cy="110" r="2.3" fill="#fff"/>
<circle cx="122" cy="110" r="2.3" fill="#fff"/>
<ellipse cx="54" cy="124" rx="10" ry="6" fill="#ff8f8f" opacity=".6"/>
<ellipse cx="146" cy="124" rx="10" ry="6" fill="#ff8f8f" opacity=".6"/>
<path d="M88 126 Q100 141 112 126 Z" fill="#7f1d1d"/>
<ellipse cx="100" cy="134" rx="6" ry="3.5" fill="#fb7185"/>
</svg>"""


def _b64_svg(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _file_atau_default(nama_file, default):
    folder = Path(__file__).parent
    for ext, mime in [("png", "image/png"), ("jpg", "image/jpeg"), ("jpeg", "image/jpeg"), ("webp", "image/webp")]:
        f = folder / f"{nama_file}.{ext}"
        if f.exists():
            return f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
    return default


def buat_lambang():
    titik = ""
    for k in range(16):
        a = math.radians(k * 22.5)
        titik += f'<circle cx="{50 + 42 * math.cos(a):.1f}" cy="{50 + 42 * math.sin(a):.1f}" r="2.2" fill="#111"/>'
    api = "M10 0 C14 6 18 10 16 17 C15 21 12 24 10 24 C7 24 4 21 4 17 C4 13 7 11 8 7 C9 9 9 10 10 11 C11 8 10 4 10 0 Z"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        '<circle cx="50" cy="50" r="48" fill="#F9A826" stroke="#111" stroke-width="3"/>'
        f'{titik}<circle cx="50" cy="50" r="35" fill="#fff" stroke="#111" stroke-width="2"/>'
        f'<path transform="translate(37,16) scale(1.3)" d="{api}" fill="#D62828"/>'
        f'<path transform="translate(44,28) scale(.7)" d="{api}" fill="#F9A826"/>'
        '<text x="50" y="68" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" '
        'font-weight="800" font-size="17" fill="#111">UJ</text>'
        '<text x="50" y="79" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" '
        'font-weight="700" font-size="7" fill="#111">1958</text></svg>'
    )


MASKOT = _file_atau_default("mascot", _b64_svg(MASCOT_SVG))
LOGO = _file_atau_default("logo", _b64_svg(buat_lambang()))

# ---------- CSS ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&family=Open+Sans:wght@400;500;600&display=swap');
:root { --o:#F9A826; --b:#0b0b0b; }
html, body, .stApp, [class*="css"] { font-family:'Open Sans', Arial, sans-serif; color:#1a1a1a; }
h1,h2,h3,h4 { font-family:'Montserrat', Arial, sans-serif !important; }
html, body, [data-testid="stAppViewContainer"], .main { overflow-x:hidden; }
.stApp { background:#fff; }
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stSidebar"],
[data-testid="collapsedControl"], [data-testid="stToolbar"], [data-testid="stDecoration"] { display:none !important; }
.block-container { max-width:1140px !important; padding:0 16px 0 !important; }
.fb { width:100vw; position:relative; left:50%; margin-left:-50vw; }
.inner { max-width:1140px; margin:0 auto; padding:0 16px; box-sizing:border-box; }

/* header */
.head { background:#f8f8f8; border-top:8px solid var(--o); padding:20px 0; }
.head .inner { display:flex; align-items:center; justify-content:space-between; gap:20px; flex-wrap:wrap; }
.brand { display:flex; align-items:center; gap:12px; }
.brand img { height:62px; }
.brand .uni { font-family:'Montserrat',sans-serif; font-weight:800; line-height:1.0; font-size:1.7rem; color:#111; }
.brand .uni b { color:var(--o); display:block; font-weight:800; }
.prof { border-left:5px solid var(--o); padding-left:14px; }
.prof .pn { font-family:'Montserrat',sans-serif; font-weight:800; font-size:1.05rem; color:#111; }
.prof .pm { font-size:.88rem; color:#555; margin-top:2px; letter-spacing:.3px; }
.ptitle { font-family:'Montserrat',sans-serif; font-weight:800; font-size:2.5rem; margin:40px 0 0; padding-bottom:22px; position:relative; border-bottom:1px dotted #c9c9c9; color:#000; }
.ptitle:after { content:""; position:absolute; left:0; bottom:-1px; width:104px; height:2px; background:#555; }
.sub { font-family:'Montserrat',sans-serif; font-weight:800; font-size:1.6rem; margin:44px 0 0; padding-bottom:16px; position:relative; border-bottom:1px dotted #c9c9c9; }
.sub:after { content:""; position:absolute; left:0; bottom:-1px; width:80px; height:2px; background:var(--o); }

/* intro maskot */
.intro { display:flex; align-items:center; gap:26px; margin:34px 0 8px; padding:20px 28px; background:#fff;
    box-shadow:0 2px 14px rgba(0,0,0,.10); border-left:6px solid var(--o); flex-wrap:wrap; }
.intro img { height:150px; animation:bob 3.4s ease-in-out infinite; }
.intro h3 { margin:0 0 6px; font-weight:800; font-size:1.25rem; }
.intro p { margin:0; color:#444; line-height:1.65; font-size:.97rem; max-width:640px; }
.intro .hi { color:var(--o); }
@keyframes bob { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }

/* kartu input (kolom Streamlit) */
[data-testid="stHorizontalBlock"] { gap:30px !important; align-items:stretch; }
[data-testid="stColumn"], [data-testid="column"] { background:#fff; box-shadow:0 2px 14px rgba(0,0,0,.10); padding:22px 24px 18px !important; }
.ctitle { font-family:'Montserrat',sans-serif; font-weight:800; font-size:1.05rem; margin:0 0 10px; padding-left:12px; border-left:5px solid var(--o); }
textarea, input { border-radius:0 !important; }
[data-testid="stWidgetLabel"] p { font-weight:600; font-size:.88rem; }

/* tombol */
div.stButton > button[kind="primary"] { background:var(--o); color:#000; border:none; border-radius:0; padding:.95rem 1rem; margin-top:14px;
    font-family:'Montserrat',sans-serif; font-weight:800; letter-spacing:1.2px; text-transform:uppercase; font-size:.95rem; width:100%; transition:all .2s; }
div.stButton > button[kind="primary"]:hover { background:#000; color:var(--o); }
div.stDownloadButton > button { border-radius:0; border:2px solid #000; font-weight:700; font-family:'Montserrat',sans-serif; }
div.stDownloadButton > button:hover { background:var(--o); border-color:var(--o); color:#000; }

/* hasil */
.done { display:flex; align-items:center; gap:18px; margin:22px 0 4px; padding:10px 24px; background:#fff7e6; border:1px solid #f3d9a4; }
.done img { height:84px; }
.done b { font-family:'Montserrat',sans-serif; font-size:1.05rem; }
.done span { color:#555; font-size:.9rem; display:block; margin-top:2px; }
.grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(310px,1fr)); gap:30px; margin:26px 0 10px; }
.gc { background:#fff; box-shadow:0 2px 14px rgba(0,0,0,.10); transition:all .25s; animation:rise .5s ease both; }
.gc:hover { box-shadow:0 10px 28px rgba(0,0,0,.20); transform:translateY(-5px); }
@keyframes rise { from{opacity:0; transform:translateY(14px)} to{opacity:1; transform:none} }
.gtop { display:flex; align-items:center; gap:16px; padding:18px 22px; }
.gtop.a { background:var(--b); color:#fff; }
.gtop.b { background:var(--o); color:#000; }
.gno { font-family:'Montserrat',sans-serif; font-weight:800; font-size:2.6rem; line-height:1; }
.gtop.a .gno { color:var(--o); }
.gt { font-family:'Montserrat',sans-serif; font-weight:800; font-size:1.1rem; }
.gs { font-size:.78rem; letter-spacing:.5px; opacity:.85; }
.glist { list-style:none; margin:0; padding:8px 22px 16px; }
.glist li { display:flex; align-items:center; gap:12px; padding:10px 0; border-bottom:1px dotted #d6d6d6; color:#1a1a1a; font-weight:500; font-size:.96rem; }
.glist li:last-child { border-bottom:none; }
.glist .n { font-family:'Montserrat',sans-serif; font-weight:800; color:var(--o); width:20px; }
.glist .k { margin-left:auto; background:#000; color:var(--o); font-family:'Montserrat',sans-serif; font-size:.64rem; font-weight:800; letter-spacing:1px; padding:3px 10px; }

/* footer */
.foot { background:#000; color:#fff; padding:34px 0; margin-top:44px; }
.foot .inner { display:flex; align-items:center; justify-content:space-between; gap:24px; flex-wrap:wrap; }
.fbrand { display:flex; align-items:center; gap:12px; }
.fbrand img { height:50px; }
.fbrand b { font-family:'Montserrat',sans-serif; font-weight:800; color:var(--o); line-height:1.05; font-size:1.1rem; }
.fprof { border-left:5px solid var(--o); padding-left:14px; font-size:.92rem; color:#ddd; }
.fprof b { display:block; font-family:'Montserrat',sans-serif; color:#fff; font-size:1rem; }
.copy { background:var(--o); color:#111; text-align:center; padding:18px 12px; font-size:.9rem; font-weight:500; }

@media (max-width:820px) { .ptitle { font-size:1.9rem; } }
</style>
""",
    unsafe_allow_html=True,
)


# ---------- Fungsi bantu ----------
def bersihkan_nama(teks):
    hasil, terlihat = [], set()
    for baris in teks.splitlines():
        nama = baris.strip()
        if nama and nama.lower() not in terlihat:
            terlihat.add(nama.lower())
            hasil.append(nama)
    return hasil


def bagi_kelompok(nama_list, jumlah_kelompok):
    acak = nama_list[:]
    random.shuffle(acak)
    kelompok = [[] for _ in range(jumlah_kelompok)]
    for i, nama in enumerate(acak):
        kelompok[i % jumlah_kelompok].append(nama)
    ketua = [random.choice(k) if k else None for k in kelompok]
    return kelompok, ketua


def kartu_html(i, anggota, ketua, tampil_ketua):
    items = ""
    for no, nama in enumerate(anggota, 1):
        tag = '<span class="k">KETUA</span>' if tampil_ketua and nama == ketua else ""
        items += f'<li><span class="n">{no}</span>{html.escape(nama)}{tag}</li>'
    gaya = "a" if i % 2 == 0 else "b"
    return (
        f'<div class="gc" style="animation-delay:{min(i, 12) * 0.06}s">'
        f'<div class="gtop {gaya}"><div class="gno">{i + 1:02d}</div>'
        f'<div><div class="gt">Kelompok {i + 1}</div><div class="gs">{len(anggota)} ANGGOTA</div></div></div>'
        f'<ul class="glist">{items}</ul></div>'
    )


# ---------- Bagian atas ----------
st.markdown(
    f'<div class="fb"><div class="head"><div class="inner">'
    f'<div class="brand"><img src="{LOGO}" alt="Lambang"><div class="uni"><b>UNIVERSITAS</b>JAYABAYA</div></div>'
    f'<div class="prof"><div class="pn">{html.escape(NAMA_MAHASISWA)}</div>'
    f'<div class="pm">NIM : {html.escape(NIM)}</div></div></div></div></div>'
    f'<div class="ptitle">Pengacak Kelompok</div>'
    f'<div class="intro"><img src="{MASKOT}" alt="Jabi">'
    f'<div><h3>Halo, aku <span class="hi">Jabi</span>, maskot Jayabaya.</h3>'
    f'<p>Masukkan daftar nama mahasiswa, tentukan jumlah kelompok atau anggota per kelompok, '
    f'lalu aku acak dan bagi secara merata.</p></div></div>',
    unsafe_allow_html=True,
)

# ---------- Input & pengaturan ----------
kiri, kanan = st.columns([1.15, 1])
nama_list = []

with kiri:
    st.markdown('<div class="ctitle">Daftar Nama</div>', unsafe_allow_html=True)
    sumber = st.radio("Sumber daftar nama", ["Ketik manual", "Upload file (.txt / .csv)"], horizontal=True)
    if sumber == "Ketik manual":
        contoh = "Andi\nBudi\nCitra\nDewi\nEka\nFajar\nGita\nHadi\nIndah\nJoko"
        teks = st.text_area("Satu nama per baris", value=contoh, height=240)
        nama_list = bersihkan_nama(teks)
    else:
        file = st.file_uploader("Upload file daftar nama", type=["txt", "csv"])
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
jumlah_kelompok, pakai_ketua = 1, True

with kanan:
    st.markdown('<div class="ctitle">Pengaturan Kelompok</div>', unsafe_allow_html=True)
    st.caption(f"Jumlah nama terdeteksi: {total}")
    if total < 2:
        st.warning("Masukkan minimal 2 nama untuk mulai membagi kelompok.")
    else:
        mode = st.radio("Cara pembagian", ["Jumlah kelompok", "Anggota per kelompok"], horizontal=True)
        if mode == "Jumlah kelompok":
            jumlah_kelompok = int(st.number_input("Jumlah kelompok", 1, total, min(3, total), 1))
        else:
            per = int(st.number_input("Anggota per kelompok", 1, total, min(4, total), 1))
            jumlah_kelompok = math.ceil(total / per)
        pakai_ketua = st.checkbox("Tentukan ketua kelompok secara acak", value=True)

# ---------- Tombol & hasil ----------
if total >= 2:
    if st.button("Acak Kelompok Sekarang", type="primary"):
        kel, ket = bagi_kelompok(nama_list, jumlah_kelompok)
        st.session_state["hasil"] = kel
        st.session_state["ketua"] = ket
        st.session_state["pakai_ketua"] = pakai_ketua

    if "hasil" in st.session_state:
        hasil = st.session_state["hasil"]
        ketua_list = st.session_state["ketua"]
        tampil_ketua = st.session_state["pakai_ketua"]

        kartu = "".join(kartu_html(i, a, ketua_list[i], tampil_ketua) for i, a in enumerate(hasil))
        st.markdown(
            f'<div class="sub">Hasil Pembagian</div>'
            f'<div class="done"><img src="{MASKOT}" alt="Jabi"><div><b>Kelompok sudah terbentuk.</b>'
            f'<span>{sum(len(k) for k in hasil)} mahasiswa dibagi ke {len(hasil)} kelompok.</span></div></div>'
            f'<div class="grid">{kartu}</div>',
            unsafe_allow_html=True,
        )

        rows = []
        for i, anggota in enumerate(hasil):
            for nama in anggota:
                rows.append({
                    "Kelompok": f"Kelompok {i + 1}",
                    "Nama": nama,
                    "Peran": "Ketua" if tampil_ketua and nama == ketua_list[i] else "Anggota",
                })
        st.download_button(
            "Unduh hasil (CSV)",
            data=pd.DataFrame(rows).to_csv(index=False).encode("utf-8"),
            file_name="hasil_kelompok.csv",
            mime="text/csv",
        )

# ---------- Footer ----------
st.markdown(
    f'<div class="fb" style="margin-top:44px"><div class="foot"><div class="inner">'
    f'<div class="fbrand"><img src="{LOGO}" alt=""><b>UNIVERSITAS<br>JAYABAYA</b></div>'
    f'<div class="fprof"><b>{html.escape(NAMA_MAHASISWA)}</b>NIM : {html.escape(NIM)}</div></div></div>'
    f'<div class="copy">Copyright © {date.today().year} {html.escape(NAMA_MAHASISWA)} – Tugas PTI 12 – Pengacak Kelompok Belajar Mahasiswa</div></div>',
    unsafe_allow_html=True,
)
