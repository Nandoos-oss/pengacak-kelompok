import random
import math
from io import StringIO

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Pengacak Kelompok Belajar", page_icon="👥", layout="wide")

st.title("👥 Pengacak Kelompok Belajar Mahasiswa")
st.write("Masukkan daftar nama mahasiswa, pilih cara pembagian, lalu klik **Acak Kelompok**.")


# ---------- Fungsi bantu ----------
def bersihkan_nama(teks):
    """Ubah teks menjadi daftar nama unik, buang baris kosong & spasi berlebih."""
    hasil, terlihat = [], set()
    for baris in teks.splitlines():
        nama = baris.strip()
        if nama and nama.lower() not in terlihat:
            terlihat.add(nama.lower())
            hasil.append(nama)
    return hasil


def bagi_kelompok(nama_list, jumlah_kelompok, seed=None):
    """Acak nama lalu bagi merata ke sejumlah kelompok (selisih maks 1 orang)."""
    rng = random.Random(seed)
    acak = nama_list[:]
    rng.shuffle(acak)
    kelompok = [[] for _ in range(jumlah_kelompok)]
    for i, nama in enumerate(acak):
        kelompok[i % jumlah_kelompok].append(nama)
    return kelompok


# ---------- Input data ----------
st.sidebar.header("⚙️ Pengaturan")

sumber = st.sidebar.radio("Sumber daftar nama", ["Ketik manual", "Upload file (.txt / .csv)"])

nama_list = []
if sumber == "Ketik manual":
    contoh = "Andi\nBudi\nCitra\nDewi\nEka\nFajar\nGita\nHadi\nIndah\nJoko"
    teks = st.text_area("Daftar nama (satu nama per baris)", value=contoh, height=250)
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
st.info(f"Jumlah mahasiswa terdeteksi: **{total}**")

# ---------- Mode pembagian ----------
if total >= 2:
    mode = st.sidebar.radio("Cara pembagian", ["Berdasarkan jumlah kelompok", "Berdasarkan jumlah anggota per kelompok"])

    if mode == "Berdasarkan jumlah kelompok":
        jml = st.sidebar.number_input("Jumlah kelompok", min_value=1, max_value=total, value=min(3, total), step=1)
        jumlah_kelompok = int(jml)
    else:
        per = st.sidebar.number_input("Anggota per kelompok", min_value=1, max_value=total, value=min(4, total), step=1)
        jumlah_kelompok = math.ceil(total / int(per))

    pakai_ketua = st.sidebar.checkbox("Tentukan ketua kelompok secara acak", value=True)
    pakai_seed = st.sidebar.checkbox("Kunci hasil acak (seed)")
    seed = None
    if pakai_seed:
        seed = st.sidebar.number_input("Nilai seed", value=42, step=1)
        st.sidebar.caption("Seed yang sama akan menghasilkan pembagian yang sama.")

    if st.button("🎲 Acak Kelompok", type="primary"):
        st.session_state["hasil"] = bagi_kelompok(nama_list, jumlah_kelompok, seed)
        st.session_state["ketua"] = pakai_ketua

    # ---------- Tampilkan hasil ----------
    if "hasil" in st.session_state:
        hasil = st.session_state["hasil"]
        tampil_ketua = st.session_state.get("ketua", False)

        st.subheader("📋 Hasil Pembagian Kelompok")
        kolom_ui = st.columns(min(3, len(hasil)))
        baris_tabel = []

        for i, anggota in enumerate(hasil):
            with kolom_ui[i % len(kolom_ui)]:
                with st.container(border=True):
                    st.markdown(f"### Kelompok {i + 1}")
                    st.caption(f"{len(anggota)} anggota")
                    ketua = random.choice(anggota) if tampil_ketua and anggota else None
                    for nama in anggota:
                        label = f"{nama} 👑 (Ketua)" if nama == ketua else nama
                        st.write(f"- {label}")
            for nama in anggota:
                baris_tabel.append({
                    "Kelompok": f"Kelompok {i + 1}",
                    "Nama": nama,
                    "Peran": "Ketua" if nama == ketua else "Anggota",
                })

        df = pd.DataFrame(baris_tabel)

        st.subheader("📊 Tabel Ringkasan")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇️ Download hasil (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="hasil_kelompok.csv",
            mime="text/csv",
        )
else:
    st.warning("Masukkan minimal 2 nama untuk mulai membagi kelompok.")

st.markdown("---")
st.caption("Tugas PTI 12 • No. 26 • Aplikasi Pengacak Kelompok Belajar Mahasiswa")
