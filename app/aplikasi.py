"""Aplikasi Split Bill Struk.

Jalankan dari folder utama proyek: streamlit run app/aplikasi.py
"""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "src"))

from splitbill.data import simpan_struk_sendiri  # noqa: E402
from splitbill.gambar import buka_foto  # noqa: E402
from splitbill.klien import ModelTidakTersedia, baca_struk, cek_server, foto_struk  # noqa: E402
from splitbill.skema import rapikan  # noqa: E402
from splitbill.tagihan import (  # noqa: E402
    bagi_tagihan,
    jumlah_tersedia,
    periksa_total,
    sisa_porsi,
    teks_pribadi,
    teks_whatsapp,
)
from splitbill.uang import rupiah  # noqa: E402
from splitbill.validasi import (  # noqa: E402
    HARGA_MAKS,
    JUMLAH_MAKS,
    NAMA_BIAYA,
    amankan_struk,
    baca_nama,
    periksa_isian,
    rapikan_alamat,
    teks_aman,
)

CONTOH = AKAR / "data" / "contoh"
JENIS_FOTO = ["jpg", "jpeg", "png", "webp", "heic", "heif"]
KOSONG = rapikan({})

TAMPILAN = Path(__file__).parent / "tampilan"
SUMBER = {
    "Unggah foto": ":material/upload:",
    "Pakai kamera": ":material/photo_camera:",
    "Struk contoh": ":material/receipt_long:",
    "Isi manual": ":material/edit:",
}
# Warna kertas nota rangkap. Urutannya sama dengan .st-key-warna* di gaya.css.
WARNA = ["#ffffff", "#fbd0dc", "#fbe68a", "#c9e2fa", "#cdebcb", "#f9d2b0"]

st.set_page_config(page_title="Split Bill Struk", page_icon=":material/receipt_long:", layout="wide")


def berkas_tampilan(nama: str) -> str:
    return (TAMPILAN / nama).read_text(encoding="utf-8")


def pasang_gaya(css: str) -> None:
    st.html(f"<style>{css}</style>")


lembar_nota = st.components.v2.component(
    "lembar_nota",
    html='<div class="semua"></div>',
    css=berkas_tampilan("nota.css"),
    js=berkas_tampilan("nota.js"),
)


def bilangan(nilai) -> int | None:
    return None if nilai is None or pd.isna(nilai) else int(nilai)


def sidik(*isi) -> str:
    return hashlib.md5(json.dumps(isi, sort_keys=True, default=str).encode()).hexdigest()[:10]


def detik(nilai: float) -> str:
    return f"{nilai:.1f}".replace(".", ",") + " detik"


def sekali(kunci: str, nilai) -> bool:
    """True hanya saat nilainya berubah, supaya pemberitahuan tidak muncul berulang."""
    berubah = st.session_state.get(kunci) != nilai
    st.session_state[kunci] = nilai
    return berubah


# ---------- Langkah 1: isi struk ----------


def pilih_struk(cara: str) -> tuple[Image.Image | None, dict | None, str]:
    """Kembalikan (foto, isi struk yang sudah diketahui, kunci unik)."""
    if cara == "Isi manual":
        st.caption("Ketik isi struk langsung di tabel. Model tidak dipakai.")
        return None, KOSONG, "manual"
    if cara == "Struk contoh":
        nama = st.selectbox(
            "Pilih contoh",
            sorted(f.stem for f in CONTOH.glob("*.json")),
            format_func=lambda n: n.replace("_", " ").capitalize(),
        )
        st.caption("Struk karangan. Isinya sudah tersedia, jadi model tidak perlu berjalan.")
        isi = json.loads((CONTOH / f"{nama}.json").read_text(encoding="utf-8"))
        return Image.open(CONTOH / f"{nama}.png"), isi, f"contoh-{nama}"
    berkas = (
        st.file_uploader("Foto struk", type=JENIS_FOTO)
        if cara == "Unggah foto"
        else st.camera_input("Foto struk")
    )
    if berkas is None:
        return None, None, ""
    try:
        return buka_foto(berkas), None, hashlib.md5(berkas.getvalue()).hexdigest()[:10]
    except ValueError as galat:
        st.error(str(galat))
        return None, None, ""


def jalankan_model(foto: Image.Image, id_foto: str, alamat: str, model: str, periksa: bool) -> None:
    """Periksa jenis foto, lalu baca isinya. Hasilnya disimpan di session_state."""
    st.session_state.pop("bukan_struk", None)
    try:
        if periksa:
            with st.spinner("Memeriksa apakah ini struk..."):
                if not foto_struk(foto, alamat, model):
                    st.session_state["bukan_struk"] = id_foto
                    st.session_state.pop("bacaan", None)
                    return
        with st.spinner("Model sedang membaca struk..."):
            hasil = baca_struk(foto, alamat, model)
    except ModelTidakTersedia as galat:
        st.error(str(galat))
        return
    urutan = st.session_state.get("urutan_baca", 0) + 1
    st.session_state["urutan_baca"] = urutan
    st.session_state["bacaan"] = (id_foto, urutan, hasil)
    if hasil.struk and hasil.struk["menu"]:
        st.toast(f"{len(hasil.struk['menu'])} menu terbaca", icon=":material/check_circle:")


def baca_dengan_model(foto: Image.Image, id_foto: str, alamat: str, model: str):
    """Kembalikan (isi struk, kunci unik), atau None kalau belum ada hasil."""
    if st.button("Baca struk", type="primary", icon=":material/document_scanner:", disabled=not alamat):
        jalankan_model(foto, id_foto, alamat, model, periksa=True)
    if st.session_state.get("bukan_struk") == id_foto:
        tempat = st.empty()
        with tempat.container():
            st.warning(
                "Foto ini tampaknya bukan struk, jadi tidak dibaca. Ganti dengan foto struk yang jelas.",
                icon=":material/image_not_supported:",
            )
            tetap = st.button("Ini memang struk, tetap baca", disabled=not alamat)
        if not tetap:
            return None
        tempat.empty()
        jalankan_model(foto, id_foto, alamat, model, periksa=False)
    id_bacaan, urutan, bacaan = st.session_state.get("bacaan", ("", 0, None))
    if bacaan is None or id_bacaan != id_foto:
        st.info('Tekan "Baca struk" untuk menjalankan model.')
        return None
    st.caption(f"Dibaca dalam {detik(bacaan.detik)}")
    if bacaan.struk is None:
        st.error("Jawaban model bukan JSON yang utuh. Baca ulang, ganti foto, atau isi tabelnya sendiri.")
        with st.expander("Lihat jawaban model"):
            st.code(bacaan.teks or "(kosong)", language=None)
    elif not bacaan.struk["menu"]:
        st.warning("Tidak ada menu yang terbaca. Pastikan fotonya struk, atau isi tabelnya sendiri.")
    return bacaan.struk or KOSONG, f"{id_foto}-{urutan}"


def koreksi_struk(struk: dict, kunci: str) -> tuple[dict, list[int]]:
    """Tabel yang bisa diedit. Kembalikan struk dan nomor tetap tiap baris menu."""
    tabel = st.data_editor(
        pd.DataFrame(struk["menu"], columns=["nm", "cnt", "price"]).astype(
            {"nm": "string", "cnt": "Int64", "price": "Int64"}
        ),
        key=f"menu-{kunci}",
        num_rows="dynamic",
        hide_index=True,
        width="stretch",
        column_config={
            "nm": st.column_config.TextColumn("Menu", width="medium", max_chars=80),
            "cnt": st.column_config.NumberColumn(
                "Jumlah", min_value=1, max_value=JUMLAH_MAKS, step=1, default=1, width="small"
            ),
            "price": st.column_config.NumberColumn(
                "Harga baris (Rp)",
                min_value=0,
                max_value=HARGA_MAKS,
                step=1,
                help="Harga untuk seluruh jumlah di baris itu, bukan harga satuan.",
            ),
        },
    )
    st.caption(
        "Harga baris adalah harga seluruh porsi. Contoh: 2 x 25.000 ditulis 50000. "
        "Untuk menghapus menu, centang barisnya lalu tekan ikon tempat sampah."
    )
    kolom = st.columns(3)

    def isian(tempat, tulisan: str, nilai: int | None, nama: str) -> int | None:
        return bilangan(
            tempat.number_input(
                tulisan, value=nilai, min_value=0, max_value=HARGA_MAKS, step=500, key=f"{nama}-{kunci}"
            )
        )

    biaya = {
        k: isian(kolom[i % 3], tulisan, struk["sub_total"][k], k)
        for i, (k, tulisan) in enumerate(NAMA_BIAYA.items())
    }
    total = isian(kolom[2], "Total", struk["total"]["total_price"], "total")

    menu, nomor = [], []
    for b in tabel.itertuples():
        nama = "" if pd.isna(b.nm) else " ".join(str(b.nm).split())
        harga = bilangan(b.price)
        if nama or harga is not None:
            menu.append({"nm": nama, "cnt": bilangan(b.cnt) or 1, "price": harga})
            nomor.append(int(b.Index))
    return {"menu": menu, "sub_total": biaya, "total": {"total_price": total}}, nomor


def tampilkan_pemeriksaan(struk: dict, kunci: str) -> bool:
    """Kembalikan True kalau tagihan boleh dihitung."""
    salah, ingat = periksa_isian(struk)
    for pesan in salah:
        st.error(teks_aman(pesan))
    if salah:
        return False
    for pesan in ingat:
        st.warning(pesan)
    cek = periksa_total(struk)
    if cek.status == "cocok":
        st.success(f"Jumlah menu dan biaya cocok dengan total {rupiah(cek.total)}.")
    elif cek.status == "sudah_termasuk":
        st.success(f"Total {rupiah(cek.total)} cocok. Pajak atau service sudah termasuk di harga menu.")
    elif cek.status == "tanpa_total":
        st.info(f"Total kosong. Dihitung dari menu dan biaya: {rupiah(cek.total)}.")
    else:
        arah = "lebih besar" if cek.selisih > 0 else "lebih kecil"
        st.warning(
            f"Total struk {rupiah(abs(cek.selisih))} {arah} daripada jumlah menu dan biaya. "
            "Cocokkan tabel dengan struknya."
        )
        # Persetujuan hanya berlaku untuk angka ini. Kalau angkanya berubah, harus disetujui lagi.
        return st.checkbox(
            "Angkanya sudah benar, tetap bagi memakai total struk", key=f"setuju-{sidik(kunci, struk)}"
        )
    return True


def tawarkan_simpan(foto: Image.Image, struk: dict, kunci: str, boleh: bool) -> None:
    with st.expander("Simpan struk ini sebagai data latih"):
        if not boleh:
            st.info("Betulkan dulu isi struknya. Label yang salah akan mengajari model hal yang salah.")
            return
        yakin = st.checkbox(
            "Tabel sudah sama dengan foto, dan tidak ada data pribadi yang terlihat",
            key=f"yakin-{sidik(kunci, struk)}",
        )
        if st.button("Simpan foto dan label", disabled=not yakin):
            nama = simpan_struk_sendiri(foto, struk, AKAR / "data" / "struk_sendiri")
            st.toast("Struk tersimpan sebagai data latih", icon=":material/bookmark_added:")
            st.caption(f"Tersimpan sebagai {nama}")


# ---------- Langkah 2: pembagian porsi ----------


def batasi_porsi(kunci_ini: str, nama: str, menu: dict, kunci_lain: dict[str, str]) -> None:
    """Dipanggil saat porsi diubah. Kelebihan dikembalikan ke sisa yang masih tersedia."""
    diambil = {o: st.session_state.get(k) or 0 for o, k in kunci_lain.items()}
    tersisa = max(sisa_porsi(menu, diambil), 0)
    if (st.session_state[kunci_ini] or 0) > tersisa:
        st.session_state[kunci_ini] = tersisa
        rincian = ", ".join(f"{o} {p}" for o, p in diambil.items() if p)
        st.session_state["pesan_porsi"] = (
            kunci_ini,
            f"{menu['nm']} hanya {jumlah_tersedia(menu)} porsi dan sudah diambil {rincian}. "
            f"Porsi {nama} dibatasi menjadi {tersisa}.",
        )
        st.toast(f"Porsi {menu['nm']} sudah habis", icon=":material/block:")


def atur_semua(kunci_menu: list[str], orang: list[str], bersama: bool) -> None:
    for k in kunci_menu:
        st.session_state[f"patungan-{k}"] = bersama
        st.session_state[f"peserta-{k}"] = list(orang)
        for o in orang:
            st.session_state[f"porsi-{k}-{o}"] = 0


def isi_patungan(k: str, orang: list[str]) -> dict[str, int]:
    kunci = f"peserta-{k}"
    # Orang yang dihapus dari daftar ikut dihapus dari patungan. Pilihan lainnya tetap.
    st.session_state[kunci] = [o for o in st.session_state.get(kunci, orang) if o in orang]
    peserta = st.multiselect("Dibagi rata untuk", orang, key=kunci, placeholder="Pilih orang")
    if peserta:
        st.caption(f":green[Dibagi rata untuk {len(peserta)} orang]")
    else:
        st.caption(":orange[Pilih minimal satu orang]")
    return {o: int(o in peserta) for o in orang}


def isi_per_orang(k: str, m: dict, orang: list[str]) -> dict[str, int]:
    kunci = {o: f"porsi-{k}-{o}" for o in orang}
    lama = {o: st.session_state.get(x) or 0 for o, x in kunci.items()}
    if sisa_porsi(m, lama) < 0:
        lama = dict.fromkeys(orang, 0)
        st.warning(f"Jumlah {teks_aman(m['nm'])} di struk berubah, jadi porsinya dikosongkan.")
    for o, x in kunci.items():
        st.session_state[x] = lama[o]

    porsi = {}
    for awal in range(0, len(orang), 4):
        for i, (tempat, o) in enumerate(zip(st.columns(4), orang[awal : awal + 4]), awal):
            kotak = tempat.container(key=f"warna{i % len(WARNA)}-{sidik(k, o)}")
            porsi[o] = kotak.number_input(
                teks_aman(o),
                min_value=0,
                max_value=jumlah_tersedia(m),
                step=1,
                key=kunci[o],
                on_change=batasi_porsi,
                args=(kunci[o], o, m, {a: b for a, b in kunci.items() if a != o}),
            )
    kunci_pesan, pesan = st.session_state.get("pesan_porsi", ("", ""))
    if kunci_pesan in kunci.values():
        st.warning(teks_aman(pesan))
        del st.session_state["pesan_porsi"]
    sisa = sisa_porsi(m, porsi)
    st.caption(
        f":orange[Sisa {sisa} dari {jumlah_tersedia(m)} porsi]" if sisa else ":green[Semua porsi sudah terbagi]"
    )
    return porsi


def isi_porsi(
    struk: dict, nomor: list[int], orang: list[str], kunci: str
) -> tuple[list[dict[str, int]], list[bool]]:
    """Kembalikan (porsi tiap menu, tanda patungan tiap menu)."""
    st.caption(
        "Isi berapa porsi yang diambil tiap orang. Jumlahnya tidak bisa melebihi struk. "
        "Untuk menu yang dimakan bersama, pilih Patungan."
    )
    kunci_menu = [f"{kunci}-{n}" for n in nomor]
    kolom = st.columns(2)
    for tempat, tulisan, ikon, bersama in (
        (kolom[0], "Patungan semua menu", ":material/group:", True),
        (kolom[1], "Kosongkan", ":material/restart_alt:", False),
    ):
        tempat.button(
            tulisan, icon=ikon, on_click=atur_semua, args=(kunci_menu, orang, bersama), width="stretch"
        )
    kemajuan = st.empty()

    semua_porsi, semua_patungan, beres = [], [], []
    for m, k in zip(struk["menu"], kunci_menu):
        id_kartu = f"kartu-{sidik(k)}"
        with st.container(key=id_kartu):
            judul, saklar = st.columns([3, 1])
            jumlah = jumlah_tersedia(m)
            satuan = ""
            if jumlah > 1 and m["price"] and m["price"] % jumlah == 0:
                satuan = f" (@ {rupiah(m['price'] // jumlah)})"
            judul.markdown(
                f"**{teks_aman(m['nm'] or 'Tanpa nama')}**, {jumlah} porsi, {rupiah(m['price'])}{satuan}"
            )
            bersama = saklar.checkbox("Patungan", key=f"patungan-{k}")
            semua_porsi.append(isi_patungan(k, orang) if bersama else isi_per_orang(k, m, orang))
            semua_patungan.append(bersama)
            terisi = any(semua_porsi[-1].values()) if bersama else not sisa_porsi(m, semua_porsi[-1])
            if terisi:
                beres.append(id_kartu)
    if beres:
        pasang_gaya(",".join(f".st-key-{i}" for i in beres) + "{--tepi:var(--beres)}")
    n = len(kunci_menu)
    kemajuan.html(
        f'<div class="maju" role="status"><div class="maju-jalur"><div class="maju-isi{" penuh" if len(beres) == n else ""}"'
        f' style="width:{len(beres) / n:.0%}"></div></div>'
        f'<span class="maju-teks">{len(beres)} dari {n} menu terbagi</span></div>'
    )
    if sekali(f"lengkap-{kunci}", len(beres) == n) and len(beres) == n:
        st.toast("Semua menu sudah terbagi", icon=":material/check_circle:")
    return semua_porsi, semua_patungan


# ---------- Langkah 3: hasil ----------


def tampilkan_tagihan(
    struk: dict, orang: list[str], porsi: list[dict[str, int]], patungan: list[bool]
) -> None:
    if not any(any(p.values()) for p in porsi):
        st.info("Isi porsinya dulu, lalu tagihan muncul di sini.")
        return
    try:
        bagian = bagi_tagihan(struk, orang, porsi, patungan)
    except ValueError as galat:
        st.warning(teks_aman(str(galat)))
        return
    lembar_nota(key="nota", data=isi_nota(struk, bagian, porsi, patungan), height="content")
    tanpa_pesanan = [b.nama for b in bagian if not b.pesanan]
    if tanpa_pesanan:
        st.info(f"Belum memesan apa pun: {teks_aman(', '.join(tanpa_pesanan))}.")


def isi_nota(struk: dict, bagian: list, porsi: list[dict[str, int]], patungan: list[bool]) -> dict:
    """Susun isi tiap lembar nota untuk ditampilkan oleh tampilan/nota.js."""
    orang = []
    for i, b in enumerate(bagian):
        baris = []
        for m, p, bersama in zip(struk["menu"], porsi, patungan):
            if p[b.nama]:
                peserta = sum(1 for x in p.values() if x)
                baris.append([m["nm"], f"patungan {peserta}" if bersama else f"{p[b.nama]} porsi", ""])
        if b.pesanan:
            baris.append(["Harga menu", rupiah(b.harga_menu), "biaya"])
            if b.biaya:
                baris.append(["Pajak dan biaya" if b.biaya > 0 else "Potongan", rupiah(abs(b.biaya)), "biaya"])
        else:
            baris.append(["Tidak memesan", "", "biaya"])
        orang.append(
            {
                "nama": b.nama,
                "bayar": b.bayar,
                "warna": WARNA[i % len(WARNA)],
                "baris": baris,
                "teks": teks_pribadi(b),
            }
        )
    return {"orang": orang, "total": sum(b.bayar for b in bagian), "teks": teks_whatsapp(bagian)}


def pakai_contoh() -> None:
    st.session_state["sumber"] = "Struk contoh"


def halaman_bagi(alamat: str, model: str) -> None:
    st.session_state.setdefault("sumber", "Unggah foto")
    cara = st.segmented_control(
        "Sumber struk",
        list(SUMBER),
        key="sumber",
        required=True,
        format_func=lambda n: f"{SUMBER[n]} {n}",
        wrap=True,
    )
    kiri, kanan = st.columns([1, 2], gap="large")
    with kiri:
        foto, isi, kunci = pilih_struk(cara)
        if foto is not None:
            st.container(key="foto").image(foto, width="stretch")
    with kanan:
        if foto is None and isi is None:
            with st.container(key="mulai"):
                st.subheader("Belum ada struk", anchor=False)
                st.write("Pilih foto struk yang lurus, terang, dan terlihat utuh sampai totalnya.")
                st.button("Coba dengan struk contoh", icon=":material/receipt_long:", on_click=pakai_contoh)
            return
        st.subheader("1. Periksa isi struk", anchor=False)
        dari_model = isi is None
        if dari_model:
            hasil = baca_dengan_model(foto, kunci, alamat, model)
            if hasil is None:
                return
            isi, kunci = hasil
        aman, catatan = amankan_struk(rapikan(isi))
        for c in catatan:
            st.warning(teks_aman(c))
        struk, nomor = koreksi_struk(aman, kunci)
        boleh = tampilkan_pemeriksaan(struk, kunci)
        if not struk["menu"]:
            return
        if dari_model:
            tawarkan_simpan(foto, struk, kunci, boleh)

        st.subheader("2. Siapa memesan apa", anchor=False)
        orang, pesan = baca_nama(st.text_input("Nama, pisahkan dengan koma", "Andi, Budi, Citra"))
        for p in pesan:
            st.warning(teks_aman(p))
        if not orang:
            st.error("Isi minimal satu nama.")
            return
        porsi, patungan = isi_porsi(struk, nomor, orang, kunci)

        st.subheader("3. Tagihan tiap orang", anchor=False)
        if boleh:
            tampilkan_tagihan(struk, orang, porsi, patungan)
        else:
            st.info("Betulkan dulu angka di langkah 1.")


# ---------- Tab perbandingan dan pengaturan ----------


def halaman_banding(alamat: str, model: str, alamat_asli: str, model_asli: str) -> None:
    st.write("Foto yang sama dibaca oleh model asli dan model hasil fine-tuning.")
    berkas = st.file_uploader("Foto struk", type=JENIS_FOTO, key="banding")
    if berkas is None:
        return
    try:
        foto = buka_foto(berkas)
    except ValueError as galat:
        st.error(str(galat))
        return
    id_foto = hashlib.md5(berkas.getvalue()).hexdigest()
    mulai = st.button("Bandingkan", type="primary", icon=":material/compare_arrows:", disabled=not (alamat and alamat_asli))
    kolom = st.columns(3, gap="large")
    kolom[0].image(foto, width="stretch")
    if mulai:
        hasil = {}
        for tempat, judul, a, m in (
            (kolom[1], "Sebelum", alamat_asli, model_asli),
            (kolom[2], "Sesudah", alamat, model),
        ):
            with tempat, st.spinner(f"{judul}: membaca..."):
                try:
                    hasil[judul] = baca_struk(foto, a, m)
                except ModelTidakTersedia as galat:
                    hasil[judul] = str(galat)
        st.session_state["hasil_banding"] = (id_foto, hasil)
    id_hasil, hasil = st.session_state.get("hasil_banding", ("", {}))
    if id_hasil != id_foto:
        return
    for tempat, (judul, h) in zip(kolom[1:], hasil.items()):
        with tempat:
            st.subheader(judul, anchor=False)
            if isinstance(h, str):
                st.error(h)
                continue
            st.caption(
                f"{detik(h.detik)}. JSON {'terbaca' if h.mentah is not None else 'rusak'}, "
                f"struktur {'tepat' if h.skema_tepat else 'tidak tepat'}."
            )
            if h.mentah is not None:
                st.json(h.mentah)
            else:
                st.code(h.teks or "(kosong)", language=None)


def isi_alamat(tulisan: str, awal: str) -> str:
    """Kembalikan alamat lengkap, atau teks kosong kalau tidak valid."""
    try:
        return rapikan_alamat(st.text_input(tulisan, awal))
    except ValueError as galat:
        st.error(str(galat))
        return ""


with st.sidebar:
    st.header("Pengaturan model")
    alamat = isi_alamat("Alamat model hasil fine-tuning", "http://localhost:8080/v1")
    model = st.text_input("Nama model", "split-bill").strip() or "split-bill"
    alamat_asli = isi_alamat("Alamat model asli", "http://localhost:8081/v1")
    model_asli = st.text_input("Nama model asli", "qwen3-vl:2b-instruct").strip() or "qwen3-vl:2b-instruct"
    if st.button("Cek koneksi", icon=":material/lan:", width="stretch"):
        for judul, a in (("Fine-tuning", alamat), ("Asli", alamat_asli)):
            if a:
                try:
                    cek_server(a)
                    st.success(f"{judul}: terhubung")
                except ModelTidakTersedia:
                    st.warning(f"{judul}: belum berjalan")
    st.caption("Untuk Ollama, isi kedua alamat dengan `localhost:11434`")

pasang_gaya(berkas_tampilan("gaya.css"))
st.title("Split Bill Struk", anchor=False)
st.write("Foto struknya, pilih siapa memesan apa, lalu kirim bagian masing-masing.")
tab_bagi, tab_banding = st.tabs(["Bagi tagihan", "Bandingkan model"])
with tab_bagi:
    halaman_bagi(alamat, model)
with tab_banding:
    halaman_banding(alamat, model, alamat_asli, model_asli)
