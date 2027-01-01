"""Mengelompokkan penyebab kesalahan dari jawaban model yang sudah tersimpan."""

from __future__ import annotations

from math import comb

from .metrik import _mirip
from .skema import rapikan, urai
from .tagihan import periksa_total
from .uang import rupiah
from .validasi import amankan_struk, periksa_isian


def _ambil(daftar: list[dict], syarat) -> dict | None:
    """Keluarkan menu pertama yang memenuhi syarat."""
    for m in daftar:
        if syarat(m):
            daftar.remove(m)
            return m
    return None


def cari_penyebab(teks: str, label: dict) -> list[tuple[str, str]]:
    """Kembalikan daftar (penyebab, rincian). Kosong berarti menu dan total sudah benar."""
    mentah = urai(teks)
    if mentah is None:
        return [("JSON rusak", "Jawaban tidak bisa dibaca")]
    tebakan = rapikan(mentah)
    hasil = []
    benar, dibaca = label["total"]["total_price"], tebakan["total"]["total_price"]
    if benar is not None and benar != dibaca:
        hasil.append(("Total salah", f"{rupiah(benar)} dibaca {rupiah(dibaca)}"))

    sisa_label, sisa_tebakan = list(label["menu"]), []
    for t in tebakan["menu"]:
        if not _ambil(sisa_label, lambda l: l["price"] == t["price"] and _mirip(l["nm"], t["nm"])):
            sisa_tebakan.append(t)
    sisa = []
    for t in sisa_tebakan:
        if l := _ambil(sisa_label, lambda l: _mirip(l["nm"], t["nm"])):
            hasil.append(("Harga salah", f"{l['nm']}: {rupiah(l['price'])} dibaca {rupiah(t['price'])}"))
        else:
            sisa.append(t)
    for t in sisa:
        if not t["price"]:
            hasil.append(("Menu Rp0 tidak ada di label", t["nm"]))
        elif l := _ambil(sisa_label, lambda l: l["price"] == t["price"]):
            hasil.append(("Nama berbeda", f"{l['nm']} dibaca {t['nm']}"))
        else:
            hasil.append(("Menu berlebih", f"{t['nm']} {rupiah(t['price'])}"))
    for l in sisa_label:
        nama = "Menu terlewat" if l["price"] else "Menu Rp0 terlewat"
        hasil.append((nama, f"{l['nm']} {rupiah(l['price'])}"))
    return hasil


def hanya_menu_gratis(penyebab: list[tuple[str, str]]) -> bool:
    """True kalau bedanya hanya menu Rp0, sehingga pembagian tagihannya tidak berubah."""
    return bool(penyebab) and all("Rp0" in nama for nama, _ in penyebab)


def terdeteksi_aplikasi(teks: str) -> bool:
    """True kalau aplikasi memberi peringatan atau menahan pembagian."""
    mentah = urai(teks)
    if mentah is None:
        return True
    struk, catatan = amankan_struk(rapikan(mentah))
    salah, ingat = periksa_isian(struk)
    return bool(catatan or salah or ingat) or periksa_total(struk).status == "selisih"


def uji_mcnemar(membaik: int, memburuk: int) -> float:
    """Nilai p dua sisi (eksak) untuk dua model yang diuji pada struk yang sama."""
    n = membaik + memburuk
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(membaik, memburuk) + 1)) / 2**n)
