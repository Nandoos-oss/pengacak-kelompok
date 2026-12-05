import base64
import calendar
import html
import math
import random
from datetime import date
from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st

# ====== ISI DATA ANDA DI SINI (boleh dikosongkan) ======
NAMA_MAHASISWA = ""      # contoh: "Nanda Putri"
NIM = ""                 # contoh: "2024123456"
# =======================================================

st.set_page_config(
    page_title="Pengacak Kelompok | Universitas Jayabaya",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Maskot "Jabi" & lambang ----------
# Maskot dibuat orisinal mengikuti warna logo (oranye, hitam, merah, api obor).
# Jika punya gambar maskot resmi: simpan sebagai mascot.png / .jpg / .webp di folder yang sama.
# Jika punya logo resmi: simpan sebagai logo.png di folder yang sama.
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
    for nama, mime in [(f"{nama_file}.png", "image/png"), (f"{nama_file}.jpg", "image/jpeg"),
                       (f"{nama_file}.jpeg", "image/jpeg"), (f"{nama_file}.webp", "image/webp")]:
        f = folder / nama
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
:root { --o:#F9A826; --b:#0b0b0b; --g:#6b6b6b; }
html, body, .stApp, [class*="css"] { font-family: 'Open Sans', Arial, sans-serif; color:#1a1a1a; }
h1,h2,h3,h4,.mont { font-family: 'Montserrat', Arial, sans-serif !important; }
html, body, [data-testid="stAppViewContainer"], .main { overflow-x: hidden; }
.stApp { background:#fff; }
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stSidebar"],
[data-testid="collapsedControl"], [data-testid="stToolbar"], [data-testid="stDecoration"] { display:none !important; }
.block-container { max-width:1140px !important; padding:0 16px 0 !important; }
.fb { width:100vw; position:relative; left:50%; margin-left:-50vw; }
.inner { max-width:1140px; margin:0 auto; padding:0 16px; box-sizing:border-box; }

/* bar atas */
.ann { background:var(--o); color:#111; text-align:center; padding:11px 0; font-weight:700; font-size:.92rem; font-family:'Montserrat',sans-serif; }
.ann span.pill { border:1.5px solid #fff; border-radius:999px; padding:4px 16px; margin-left:18px; color:#fff; font-size:.85rem; }
.topnav { background:#000; padding:20px 0; }
.topnav .inner { display:flex; justify-content:center; gap:14px; flex-wrap:wrap; font-family:'Montserrat',sans-serif; font-weight:700; font-size:.82rem; color:var(--o); }
.topnav .sep { color:#fff; }
.head { background:#f8f8f8; padding:22px 0 20px; }
.head .inner { display:flex; align-items:center; justify-content:space-between; gap:20px; flex-wrap:wrap; }
.brand { display:flex; align-items:center; gap:12px; }
.brand img { height:62px; }
.brand .small { font-size:.66rem; color:#555; letter-spacing:.4px; }
.brand .uni { font-family:'Montserrat',sans-serif; font-weight:800; line-height:1.0; font-size:1.7rem; color:#111; }
.brand .uni b { color:var(--o); display:block; font-weight:800; }
.menu { display:flex; gap:22px; flex-wrap:wrap; font-family:'Montserrat',sans-serif; font-weight:500; font-size:.8rem; color:#555; letter-spacing:.3px; }
.menu .on { color:var(--o); font-weight:700; }
.crumb { font-size:.9rem; color:#444; padding:34px 0 0; }
.crumb b { color:var(--o); font-weight:500; }
.ptitle { font-family:'Montserrat',sans-serif; font-weight:800; font-size:2.5rem; margin:34px 0 0; padding-bottom:22px; position:relative; border-bottom:1px dotted #c9c9c9; color:#000; }
.ptitle:after { content:""; position:absolute; left:0; bottom:-1px; width:104px; height:2px; background:#555; }
.sub { font-family:'Montserrat',sans-serif; font-weight:800; font-size:1.6rem; margin:44px 0 0; padding-bottom:16px; position:relative; border-bottom:1px dotted #c9c9c9; }
.sub:after { content:""; position:absolute; left:0; bottom:-1px; width:80px; height:2px; background:var(--o); }

/* kartu intro maskot */
.intro { display:flex; align-items:center; gap:26px; margin:34px 0 8px; padding:20px 28px; background:#fff;
    box-shadow:0 2px 14px rgba(0,0,0,.10); border-left:6px solid var(--o); flex-wrap:wrap; }
.intro img { height:150px; animation:bob 3.4s ease-in-out infinite; }
.intro h3 { margin:0 0 6px; font-weight:800; font-size:1.25rem; }
.intro p { margin:0; color:#444; line-height:1.65; font-size:.97rem; max-width:640px; }
.intro .hi { color:var(--o); }
@keyframes bob { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }

/* kartu kontrol (kolom Streamlit) */
[data-testid="stHorizontalBlock"] { gap:30px !important; align-items:stretch; }
[data-testid="stColumn"], [data-testid="column"] { background:#fff; box-shadow:0 2px 14px rgba(0,0,0,.10); padding:22px 24px 18px !important; }
.ctitle { font-family:'Montserrat',sans-serif; font-weight:800; font-size:1.05rem; margin:0 0 10px; padding-left:12px; border-left:5px solid var(--o); }
textarea, input { border-radius:0 !important; }
[data-testid="stWidgetLabel"] p { font-weight:600; font-size:.88rem; }

/* statistik */
.stats { display:grid; grid-template-columns:repeat(3,1fr); gap:30px; margin:26px 0 14px; }
.st1 { background:var(--b); padding:20px 22px; border-bottom:5px solid var(--o); }
.st1 .n { font-family:'Montserrat',sans-serif; font-weight:800; color:var(--o); font-size:2.5rem; line-height:1; }
.st1 .l { color:#fff; font-size:.74rem; letter-spacing:1.4px; text-transform:uppercase; margin-top:8px; font-weight:600; }

/* tombol */
div.stButton > button[kind="primary"] { background:var(--o); color:#000; border:none; border-radius:0; padding:.95rem 1rem;
    font-family:'Montserrat',sans-serif; font-weight:800; letter-spacing:1.2px; text-transform:uppercase; font-size:.95rem; width:100%; transition:all .2s; }
div.stButton > button[kind="primary"]:hover { background:#000; color:var(--o); }
div.stDownloadButton > button { border-radius:0; border:2px solid #000; font-weight:700; font-family:'Montserrat',sans-serif; }
div.stDownloadButton > button:hover { background:var(--o); border-color:var(--o); color:#000; }
button[data-baseweb="tab"] { font-family:'Montserrat',sans-serif; font-weight:700; }

/* banner hasil */
.done { display:flex; align-items:center; gap:18px; margin:22px 0 4px; padding:10px 24px; background:#fff7e6; border:1px solid #f3d9a4; }
.done img { height:84px; }
.done b { font-family:'Montserrat',sans-serif; font-size:1.05rem; }
.done span { color:#555; font-size:.9rem; display:block; margin-top:2px; }

/* kartu kelompok */
.grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(310px,1fr)); gap:30px; margin:26px 0 10px; }
.gc { background:#fff; box-shadow:0 2px 14px rgba(0,0,0,.10); transition:all .25s; animation:rise .5s ease both; }
.gc:hover { box-shadow:0 10px 28px rgba(0,0,0,.20); transform:translateY(-5px); }
@keyframes rise { from{opacity:0; transform:translateY(14px)} to{opacity:1; transform:none} }
.gtop { display:flex; align-items:center; gap:16px; padding:18px 22px; }
.gtop.a { background:var(--b); color:#fff; }
.gtop.b { background:var(--o); color:#000; }
.gno { font-family:'Montserrat',sans-serif; font-weight:800; font-size:2.6rem; line-height:1; opacity:.95; }
.gtop.a .gno { color:var(--o); }
.gt { font-family:'Montserrat',sans-serif; font-weight:800; font-size:1.1rem; }
.gs { font-size:.78rem; letter-spacing:.5px; opacity:.85; }
.glist { list-style:none; margin:0; padding:8px 22px 16px; }
.glist li { display:flex; align-items:center; gap:12px; padding:10px 0; border-bottom:1px dotted #d6d6d6; color:#1a1a1a; font-weight:500; font-size:.96rem; }
.glist li:last-child { border-bottom:none; }
.glist .n { font-family:'Montserrat',sans-serif; font-weight:800; color:var(--o); width:20px; }
.glist .k { margin-left:auto; background:#000; color:var(--o); font-family:'Montserrat',sans-serif; font-size:.64rem; font-weight:800; letter-spacing:1px; padding:3px 10px; }

/* footer */
.foot { background:#000; color:#fff; padding:46px 0 36px; margin-top:44px; }
.fgrid { display:grid; grid-template-columns:1.25fr 1fr 1fr 1fr; gap:34px; }
.foot h4 { font-size:.82rem; font-weight:600; letter-spacing:.5px; margin:0 0 20px; padding-bottom:12px; border-bottom:1px dotted #444; position:relative; color:#fff; text-transform:uppercase; }
.foot h4:after { content:""; position:absolute; left:0; bottom:-1px; width:70px; height:2px; background:var(--o); }
.foot ul { list-style:none; margin:0; padding:0; }
.foot li { padding:5px 0; font-size:.93rem; color:#e8e8e8; }
.foot li:before { content:"›"; margin-right:9px; color:var(--o); }
.fbrand { display:flex; align-items:center; gap:10px; margin-bottom:16px; }
.fbrand img { height:44px; }
.fbrand b { font-family:'Montserrat',sans-serif; font-weight:800; color:var(--o); line-height:1.05; font-size:1.05rem; }
.foot p { font-size:.9rem; line-height:1.7; color:#ddd; margin:0 0 10px; }
.foot .mini { height:96px; }
.cal { background:var(--o); width:100%; max-width:212px; color:#111; font-size:.72rem; }
.cal .m { text-align:center; font-weight:700; padding:7px 0 5px; color:#fff; font-family:'Montserrat',sans-serif; }
.cal table { width:100%; background:#fff; border-collapse:collapse; }
.cal th { color:var(--o); padding:6px 0; font-weight:800; font-size:.68rem; }
.cal td { text-align:center; padding:5px 0; color:#111; font-weight:600; font-size:.72rem; }
.cal td.mg { color:#d00; }
.cal td.hr { background:var(--o); color:#000; font-weight:800; }
.copy { background:var(--o); color:#111; text-align:center; padding:19px 12px; font-size:.9rem; font-weight:500; }

@media (max-width:820px) {
  .stats { grid-template-columns:1fr; }
  .fgrid { grid-template-columns:1fr 1fr; }
  .menu { display:none; }
  .ptitle { font-size:1.9rem; }
}
@media (max-width:520px) { .fgrid { grid-template-columns:1fr; } .topnav .inner { font-size:.72rem; } }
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


def kalender_html():
    h = date.today()
    bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    baris = ""
    for minggu in calendar.Calendar(firstweekday=6).monthdayscalendar(h.year, h.month):
        baris += "<tr>"
        for idx, hari in enumerate(minggu):
            if hari == 0:
                baris += "<td></td>"
            else:
                kls = "hr" if hari == h.day else ("mg" if idx == 0 else "")
                baris += f'<td class="{kls}">{hari}</td>'
        baris += "</tr>"
    return (
        f'<div class="cal"><div class="m">{bulan[h.month - 1]} {h.year}</div><table>'
        "<tr><th>M</th><th>S</th><th>S</th><th>R</th><th>K</th><th>J</th><th>S</th></tr>"
        f"{baris}</table></div>"
    )


# ---------- Bagian atas halaman ----------
st.markdown(
    f'<div class="fb"><div class="ann">Tugas PTI 12 &nbsp;•&nbsp; Aplikasi Python &amp; Streamlit'
    f'<span class="pill">Nomor 26</span></div>'
    f'<div class="topnav"><div class="inner"><span>Beranda</span><span class="sep">|</span>'
    f'<span>Pengacak</span><span class="sep">|</span><span>Hasil</span><span class="sep">|</span><span>Tentang</span></div></div>'
    f'<div class="head"><div class="inner"><div class="brand"><img src="{LOGO}" alt="Lambang">'
    f'<div><div class="small">tugas mata kuliah PTI</div>'
    f'<div class="uni"><b>UNIVERSITAS</b>JAYABAYA</div></div></div>'
    f'<div class="menu"><span>PROFIL</span><span>AKADEMIK</span><span class="on">PENGACAK KELOMPOK</span>'
    f'<span>ALUMNI</span></div></div></div></div>'
    f'<div class="crumb">Beranda &nbsp;›&nbsp; <b>Pengacak Kelompok</b></div>'
    f'<div class="ptitle">Pengacak Kelompok</div>'
    f'<div class="intro"><img src="{MASKOT}" alt="Jabi">'
    f'<div><h3>Halo, aku <span class="hi">Jabi</span>, maskot Jayabaya.</h3>'
    f'<p>Masukkan daftar nama mahasiswa, tentukan jumlah kelompok atau anggota per kelompok, '
    f'lalu aku acak dan bagi secara merata. Ketua kelompok juga bisa dipilih otomatis.</p></div></div>',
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
jumlah_kelompok, pakai_ketua, seed = 1, True, None

with kanan:
    st.markdown('<div class="ctitle">Pengaturan Kelompok</div>', unsafe_allow_html=True)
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
        pakai_seed = st.checkbox("Kunci hasil acak (seed)")
        if pakai_seed:
            seed = int(st.number_input("Nilai seed", value=42, step=1))
            st.caption("Seed yang sama menghasilkan pembagian yang sama.")

# ---------- Statistik & tombol ----------
if total >= 2:
    u_min, u_max = total // jumlah_kelompok, math.ceil(total / jumlah_kelompok)
    ukuran = str(u_min) if u_min == u_max else f"{u_min}–{u_max}"
    st.markdown(
        f'<div class="stats">'
        f'<div class="st1"><div class="n">{total}</div><div class="l">Total Mahasiswa</div></div>'
        f'<div class="st1"><div class="n">{jumlah_kelompok}</div><div class="l">Jumlah Kelompok</div></div>'
        f'<div class="st1"><div class="n">{ukuran}</div><div class="l">Anggota per Kelompok</div></div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Acak Kelompok Sekarang", type="primary"):
        kel, ket = bagi_kelompok(nama_list, jumlah_kelompok, seed)
        st.session_state["hasil"] = kel
        st.session_state["ketua"] = ket
        st.session_state["pakai_ketua"] = pakai_ketua
        st.toast("Kelompok berhasil diacak", icon="🔥")

    if "hasil" in st.session_state:
        hasil = st.session_state["hasil"]
        ketua_list = st.session_state["ketua"]
        tampil_ketua = st.session_state["pakai_ketua"]

        st.markdown(
            f'<div class="sub">Hasil Pembagian</div>'
            f'<div class="done"><img src="{MASKOT}" alt="Jabi"><div><b>Kelompok sudah terbentuk.</b>'
            f'<span>{sum(len(k) for k in hasil)} mahasiswa dibagi ke {len(hasil)} kelompok. Selamat belajar bersama.</span></div></div>',
            unsafe_allow_html=True,
        )
        tab1, tab2 = st.tabs(["Kartu Kelompok", "Tabel & Unduh"])

        with tab1:
            kartu = "".join(kartu_html(i, a, ketua_list[i], tampil_ketua) for i, a in enumerate(hasil))
            st.markdown(f'<div class="grid">{kartu}</div>', unsafe_allow_html=True)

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
                "Unduh hasil (CSV)",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="hasil_kelompok.csv",
                mime="text/csv",
            )

# ---------- Footer ----------
identitas = ""
if NAMA_MAHASISWA:
    identitas = f"<li>{html.escape(NAMA_MAHASISWA)}</li>"
if NIM:
    identitas += f"<li>NIM {html.escape(NIM)}</li>"
tahun = date.today().year
st.markdown(
    f'<div class="fb" style="margin-top:44px"><div class="foot"><div class="inner"><div class="fgrid">'
    f'<div><div class="fbrand"><img src="{LOGO}" alt=""><b>UNIVERSITAS<br>JAYABAYA</b></div>'
    f'<p>Aplikasi pengacak kelompok belajar mahasiswa otomatis dari daftar nama.</p>'
    f'<img class="mini" src="{MASKOT}" alt="Jabi"></div>'
    f'<div><h4>Tugas PTI 12</h4><ul><li>Nomor tugas 26</li><li>Bahasa Python</li><li>Hosting Streamlit</li>{identitas}</ul></div>'
    f'<div><h4>Fitur</h4><ul><li>Acak adil &amp; merata</li><li>Ketua kelompok otomatis</li>'
    f'<li>Upload TXT / CSV</li><li>Unduh hasil CSV</li></ul></div>'
    f'<div><h4>Kalender</h4>{kalender_html()}</div>'
    f'</div></div></div>'
    f'<div class="copy">Copyright © {tahun} Tugas PTI 12 – Pengacak Kelompok Belajar Mahasiswa – Universitas Jayabaya</div></div>',
    unsafe_allow_html=True,
)
