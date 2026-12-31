"""Aplikasi Split Bill Struk.

Jalankan dari folder utama proyek: streamlit run app/aplikasi.py
"""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image, UnidentifiedImageError

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "src"))

from splitbill.data import simpan_struk_sendiri  # noqa: E402
from splitbill.klien import ModelTidakTersedia, baca_struk  # noqa: E402
from splitbill.skema import rapikan  # noqa: E402
from splitbill.tagihan import bagi_tagihan, periksa_total, teks_whatsapp  # noqa: E402
from splitbill.uang import rupiah  # noqa: E402

CONTOH = AKAR / "data" / "contoh"
NAMA_BIAYA = {
    "subtotal_price": "Subtotal",
    "discount_price": "Diskon",
    "service_price": "Service",
    "tax_price": "Pajak",
    "othersvc_price": "Biaya lain",
}

st.set_page_config(page_title="Split Bill Struk", layout="wide")


def bilangan(nilai) -> int | None:
    return None if nilai is None or pd.isna(nilai) else int(nilai)


def sidik(*isi) -> str:
    return hashlib.md5(json.dumps(isi, sort_keys=True, default=str).encode()).hexdigest()[:10]


def pilih_gambar() -> tuple[Image.Image | None, dict | None, str]:
    """Kembalikan (gambar, label contoh atau None, kunci unik)."""
    cara = st.radio("Sumber struk", ["Unggah foto", "Pakai kamera", "Struk contoh"], horizontal=True)
    if cara == "Struk contoh":
        nama = st.selectbox(
            "Pilih contoh",
            sorted(f.stem for f in CONTOH.glob("*.json")),
            format_func=lambda n: n.replace("_", " ").capitalize(),
        )
        st.caption("Struk karangan. Isinya sudah tersedia, jadi model tidak perlu berjalan.")
        label = json.loads((CONTOH / f"{nama}.json").read_text(encoding="utf-8"))
        return Image.open(CONTOH / f"{nama}.png"), label, f"contoh-{nama}"
    berkas = (
        st.file_uploader("Foto struk", type=["jpg", "jpeg", "png", "webp"])
        if cara == "Unggah foto"
        else st.camera_input("Foto struk")
    )
    if berkas is None:
        return None, None, ""
    try:
        gambar = Image.open(berkas)
        gambar.load()
    except (UnidentifiedImageError, OSError):
        st.error("Berkas ini tidak bisa dibuka sebagai gambar. Coba foto lain.")
        return None, None, ""
    return gambar, None, hashlib.md5(berkas.getvalue()).hexdigest()[:10]


def koreksi_struk(struk: dict, kunci: str) -> dict:
    """Tabel yang bisa diedit, supaya salah baca model bisa dibetulkan."""
    menu = st.data_editor(
        pd.DataFrame(struk["menu"], columns=["nm", "cnt", "price"]).astype(
            {"nm": "string", "cnt": "Int64", "price": "Int64"}
        ),
        key=f"menu-{kunci}",
        num_rows="dynamic",
        hide_index=True,
        width="stretch",
        column_config={
            "nm": st.column_config.TextColumn("Menu", width="medium"),
            "cnt": st.column_config.NumberColumn("Jumlah", min_value=1, step=1, width="small"),
            "price": st.column_config.NumberColumn("Harga baris (Rp)", step=1),
        },
    )
    kolom = st.columns(3)
    biaya = {}
    for i, (nama, tulisan) in enumerate(NAMA_BIAYA.items()):
        biaya[nama] = kolom[i % 3].number_input(
            tulisan, value=struk["sub_total"][nama], min_value=0, step=500, key=f"{nama}-{kunci}"
        )
    total = kolom[2].number_input(
        "Total", value=struk["total"]["total_price"], min_value=0, step=500, key=f"total-{kunci}"
    )
    baris = [
        {
            "nm": "" if pd.isna(b.nm) else str(b.nm).strip(),
            "cnt": bilangan(b.cnt),
            "price": bilangan(b.price),
        }
        for b in menu.itertuples()
    ]
    return {
        "menu": [b for b in baris if b["nm"] or b["price"] is not None],
        "sub_total": {k: bilangan(v) for k, v in biaya.items()},
        "total": {"total_price": bilangan(total)},
    }


def tampilkan_pemeriksaan(struk: dict) -> bool:
    """Kembalikan True kalau tagihan boleh dihitung."""
    cek = periksa_total(struk)
    if cek.status == "cocok":
        st.success(f"Jumlah menu dan biaya cocok dengan total {rupiah(cek.total)}.")
    elif cek.status == "sudah_termasuk":
        st.success(f"Total {rupiah(cek.total)} cocok. Pajak atau service sudah termasuk di harga menu.")
    elif cek.status == "tanpa_total":
        st.info(f"Total tidak terbaca. Dihitung dari menu dan biaya: {rupiah(cek.total)}.")
    else:
        arah = "lebih besar" if cek.selisih > 0 else "lebih kecil"
        st.warning(
            f"Total struk {rupiah(abs(cek.selisih))} {arah} daripada jumlah menu dan biaya. "
            "Cocokkan tabel dengan fotonya."
        )
        return st.checkbox("Angkanya sudah benar, tetap bagi memakai total struk")
    return True


def isi_porsi(struk: dict, orang: list[str], kunci: str) -> list[dict[str, int]]:
    st.caption("Isi porsi tiap orang. Menu yang dimakan bersama diisi 1 untuk setiap orang.")
    rata = st.checkbox("Mulai dari bagi rata", key=f"rata-{kunci}")
    kolom_menu = "Menu"
    while kolom_menu in orang:
        kolom_menu += " "
    awal = pd.DataFrame({kolom_menu: [f"{m['nm']} ({rupiah(m['price'])})" for m in struk["menu"]]})
    for o in orang:
        awal[o] = int(rata)
    tabel = st.data_editor(
        awal,
        key=f"porsi-{sidik(kunci, orang, struk['menu'], rata)}",
        hide_index=True,
        disabled=[kolom_menu],
        width="stretch",
        column_config={o: st.column_config.NumberColumn(o, min_value=0, step=1) for o in orang},
    )
    return [{o: bilangan(b[o]) or 0 for o in orang} for b in tabel.to_dict("records")]


def tampilkan_tagihan(struk: dict, orang: list[str], porsi: list[dict[str, int]]) -> None:
    if not any(any(p.values()) for p in porsi):
        st.info("Isi porsinya dulu, lalu tagihan muncul di sini.")
        return
    try:
        bagian = bagi_tagihan(struk, orang, porsi)
    except ValueError as galat:
        st.warning(str(galat))
        return
    for awal in range(0, len(bagian), 3):
        for kolom, b in zip(st.columns(3), bagian[awal : awal + 3]):
            with kolom.container(border=True):
                st.write(b.nama)
                st.subheader(rupiah(b.bayar), anchor=False)
                st.caption(", ".join(b.pesanan) or "Tidak memesan")
                st.caption(f"Menu {rupiah(b.harga_menu)}, pajak dan biaya {rupiah(b.biaya)}")
    st.write(f"Total semua orang: **{rupiah(sum(b.bayar for b in bagian))}**")
    st.caption("Salin untuk WhatsApp")
    st.code(teks_whatsapp(bagian), language=None)


def halaman_bagi(alamat: str, model: str) -> None:
    kiri, kanan = st.columns([1, 2], gap="large")
    with kiri:
        gambar, label, id_gambar = pilih_gambar()
        if gambar is not None:
            st.image(gambar, width="stretch")
    if gambar is None:
        kanan.info("Pilih foto struk untuk mulai.")
        return

    with kanan:
        st.subheader("1. Periksa isi struk")
        if label is not None:
            struk, kunci = rapikan(label), id_gambar
        else:
            if st.button("Baca struk", type="primary"):
                try:
                    with st.spinner("Model sedang membaca struk..."):
                        st.session_state["bacaan"] = (id_gambar, baca_struk(gambar, alamat, model))
                except ModelTidakTersedia as galat:
                    st.error(str(galat))
            id_bacaan, bacaan = st.session_state.get("bacaan", ("", None))
            if bacaan is None or id_bacaan != id_gambar:
                st.info('Tekan "Baca struk" untuk menjalankan model.')
                return
            if bacaan.struk is None:
                st.error("Jawaban model bukan JSON yang utuh. Coba foto yang lebih jelas.")
                st.code(bacaan.teks or "(kosong)", language=None)
                return
            st.caption(f"Dibaca dalam {bacaan.detik:.1f} detik")
            struk, kunci = bacaan.struk, sidik(id_gambar, bacaan.teks)

        struk = koreksi_struk(struk, kunci)
        if not struk["menu"]:
            st.warning("Belum ada menu. Tambahkan baris di tabel.")
            return
        boleh = tampilkan_pemeriksaan(struk)
        if label is None:
            with st.expander("Simpan struk ini sebagai data latih"):
                st.write("Pastikan tabel sudah sama dengan foto dan tidak ada data pribadi yang terlihat.")
                if st.button("Simpan foto dan label"):
                    nama = simpan_struk_sendiri(gambar, struk, AKAR / "data" / "struk_sendiri")
                    st.success(f"Tersimpan sebagai {nama}")

        st.subheader("2. Siapa memesan apa")
        teks = st.text_input("Nama, pisahkan dengan koma", "Andi, Budi, Citra")
        orang = list(dict.fromkeys(n.strip() for n in teks.split(",") if n.strip()))
        if not orang:
            st.warning("Isi minimal satu nama.")
            return
        porsi = isi_porsi(struk, orang, kunci)

        st.subheader("3. Tagihan tiap orang")
        if boleh:
            tampilkan_tagihan(struk, orang, porsi)
        else:
            st.info("Betulkan dulu angka di langkah 1.")


def halaman_banding(alamat: str, model: str, alamat_asli: str, model_asli: str) -> None:
    st.write("Foto yang sama dibaca oleh model asli dan model hasil fine-tuning.")
    berkas = st.file_uploader("Foto struk", type=["jpg", "jpeg", "png", "webp"], key="banding")
    if berkas is None:
        return
    mulai = st.button("Bandingkan", type="primary")
    kolom = st.columns(3, gap="large")
    kolom[0].image(berkas, width="stretch")
    if not mulai:
        return
    pasangan = (("Sebelum", alamat_asli, model_asli), ("Sesudah", alamat, model))
    for tempat, (judul, a, m) in zip(kolom[1:], pasangan):
        with tempat:
            st.subheader(judul)
            try:
                with st.spinner("Membaca..."):
                    hasil = baca_struk(Image.open(berkas), a, m)
            except (ModelTidakTersedia, UnidentifiedImageError, OSError) as galat:
                st.error(str(galat))
                continue
            st.caption(
                f"{hasil.detik:.1f} detik. JSON {'terbaca' if hasil.mentah is not None else 'rusak'}, "
                f"struktur {'tepat' if hasil.skema_tepat else 'tidak tepat'}."
            )
            if hasil.mentah is not None:
                st.json(hasil.mentah)
            else:
                st.code(hasil.teks or "(kosong)", language=None)


with st.sidebar:
    st.header("Pengaturan model")
    alamat = st.text_input("Alamat model hasil fine-tuning", "http://localhost:8080/v1")
    model = st.text_input("Nama model", "split-bill")
    alamat_asli = st.text_input("Alamat model asli", "http://localhost:8081/v1")
    model_asli = st.text_input("Nama model asli", "qwen3-vl:2b-instruct")
    st.caption("Untuk Ollama, isi kedua alamat dengan http://localhost:11434/v1")

st.title("Split Bill Struk")
tab_bagi, tab_banding = st.tabs(["Bagi tagihan", "Bandingkan model"])
with tab_bagi:
    halaman_bagi(alamat, model)
with tab_banding:
    halaman_banding(alamat, model, alamat_asli, model_asli)
