"""Pemeriksaan semua isian pengguna dan jawaban model sebelum dipakai aplikasi."""

from __future__ import annotations

import copy
import re
from urllib.parse import urlparse

from .skema import KUNCI_SUBTOTAL
from .tagihan import TOLERANSI
from .uang import rupiah

HARGA_MAKS = 1_000_000_000
JUMLAH_MAKS = 999
ORANG_MAKS = 20
NAMA_MAKS = 25


def amankan_struk(struk: dict) -> tuple[dict, list[str]]:
    """Betulkan hasil bacaan yang mustahil. Kembalikan struk dan catatan perubahannya."""
    struk = copy.deepcopy(struk)
    catatan = []
    menu, potongan = [], 0
    for m in struk["menu"]:
        nama = m["nm"] or "Menu tanpa nama"
        if m["price"] is not None and abs(m["price"]) > HARGA_MAKS:
            catatan.append(f"Harga {nama} tidak masuk akal, jadi dikosongkan.")
            m["price"] = None
        if m["cnt"] is None:
            m["cnt"] = 1
        elif not 1 <= m["cnt"] <= JUMLAH_MAKS:
            catatan.append(f"Jumlah {nama} tidak masuk akal, jadi diubah menjadi 1.")
            m["cnt"] = 1
        if m["price"] is not None and m["price"] < 0:
            potongan -= m["price"]
            catatan.append(f"{nama} ({rupiah(m['price'])}) dipindahkan ke Diskon karena harganya minus.")
            continue
        menu.append(m)
    struk["menu"] = menu

    sub = struk["sub_total"]
    for blok, kunci, nama in [(sub, k, NAMA_BIAYA[k]) for k in KUNCI_SUBTOTAL] + [
        (struk["total"], "total_price", "Total")
    ]:
        if blok[kunci] is not None and not 0 <= blok[kunci] <= HARGA_MAKS:
            catatan.append(f"{nama} tidak masuk akal, jadi dikosongkan.")
            blok[kunci] = None
    # Kalau diskon total sudah mencakup potongan per baris, jangan dihitung dua kali.
    sub["discount_price"] = max(sub["discount_price"] or 0, potongan) or None
    return struk, catatan


NAMA_BIAYA = {
    "subtotal_price": "Subtotal",
    "discount_price": "Diskon",
    "service_price": "Service",
    "tax_price": "Pajak",
    "othersvc_price": "Biaya lain",
}


def periksa_isian(struk: dict) -> tuple[list[str], list[str]]:
    """Kembalikan (kesalahan yang harus dibetulkan, peringatan yang boleh dilewati)."""
    salah, ingat = [], []
    menu = struk["menu"]
    if not menu:
        return ["Belum ada menu. Tambahkan baris di tabel."], []
    for i, m in enumerate(menu, 1):
        if not m["nm"]:
            salah.append(f"Baris {i} belum punya nama menu.")
        if m["price"] is None:
            salah.append(f"Harga {m['nm'] or f'baris {i}'} belum diisi. Isi 0 kalau gratis.")
    if salah:
        return salah, []

    sub = {k: v or 0 for k, v in struk["sub_total"].items()}
    jumlah = sum(m["price"] for m in menu)
    if jumlah == 0:
        return ["Semua harga masih nol, jadi tagihan tidak bisa dibagi."], []
    if sub["discount_price"] > jumlah:
        salah.append(f"Diskon {rupiah(sub['discount_price'])} melebihi jumlah harga menu {rupiah(jumlah)}.")
    for kunci in ("service_price", "tax_price", "othersvc_price"):
        if sub[kunci] > jumlah:
            salah.append(f"{NAMA_BIAYA[kunci]} {rupiah(sub[kunci])} melebihi jumlah harga menu {rupiah(jumlah)}.")
    total = struk["total"]["total_price"]
    if total == 0 and jumlah > sub["discount_price"]:
        salah.append("Total tidak boleh nol. Kosongkan kalau tidak terbaca.")

    tercetak = struk["sub_total"]["subtotal_price"]
    if tercetak is not None:
        biaya = sub["service_price"] + sub["tax_price"] + sub["othersvc_price"]
        wajar = {jumlah, jumlah - sub["discount_price"], jumlah - sub["tax_price"],
                 jumlah - biaya, jumlah + sub["service_price"]}
        if min(abs(tercetak - w) for w in wajar) > TOLERANSI:
            ingat.append(
                f"Subtotal {rupiah(tercetak)} berbeda dari jumlah harga menu {rupiah(jumlah)}. "
                "Mungkin ada menu yang terlewat atau harganya salah baca."
            )
    return salah, ingat


def baca_nama(teks: str) -> tuple[list[str], list[str]]:
    """Pisahkan daftar nama. Kembalikan (nama yang dipakai, pesan untuk nama yang ditolak)."""
    orang, pesan, dipakai = [], [], set()
    for potongan in re.split(r"[,;\n]", teks):
        nama = " ".join(potongan.split())
        if not nama:
            continue
        if not any(h.isalpha() for h in nama):
            pesan.append(f'"{nama}" dilewati karena tidak memuat huruf.')
        elif len(nama) > NAMA_MAKS:
            pesan.append(f'"{nama[:NAMA_MAKS]}..." dilewati karena lebih dari {NAMA_MAKS} karakter.')
        elif nama.casefold() in dipakai:
            pesan.append(f'"{nama}" sudah ada. Tambahkan pembeda, misalnya "{nama} 2".')
        elif len(orang) == ORANG_MAKS:
            pesan.append(f"Maksimal {ORANG_MAKS} orang. Nama setelah {orang[-1]} dilewati.")
            break
        else:
            dipakai.add(nama.casefold())
            orang.append(nama)
    return orang, pesan


def rapikan_alamat(teks: str) -> str:
    """Lengkapi alamat server. "localhost:8080" menjadi "http://localhost:8080/v1"."""
    alamat = teks.strip()
    if not alamat:
        raise ValueError("Alamat model belum diisi.")
    if "://" not in alamat:
        alamat = f"http://{alamat}"
    bagian = urlparse(alamat)
    try:
        sah = bagian.scheme in ("http", "https") and bagian.hostname and (bagian.port or True)
    except ValueError:
        sah = False
    if not sah or re.search(r"\s", alamat):
        raise ValueError(f'Alamat "{teks.strip()}" tidak valid. Contoh: http://localhost:8080/v1')
    jalur = bagian.path.rstrip("/").removesuffix("/chat/completions") or "/v1"
    return f"{bagian.scheme}://{bagian.netloc}{jalur}"


def teks_aman(teks: str) -> str:
    """Cegah tanda seperti * atau $ di nama menu mengubah tampilan."""
    return re.sub(r"([\\`*_\[\]$~:#<>|])", r"\\\1", teks)
