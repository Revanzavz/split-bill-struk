"""Mengubah tulisan harga dan jumlah pada struk menjadi angka."""

from __future__ import annotations

import re

_ANGKA = re.compile(r"\d(?:[\d.,]*\d)?")


def ke_angka(nilai) -> int | None:
    """Ubah harga apa pun menjadi rupiah bulat, atau None kalau tidak ada angkanya.

    "Rp 50.000" -> 50000, "75,000" -> 75000, "45.500,00" -> 45500,
    "25k" -> 25000, "-5.000" dan "(5.000)" -> -5000.
    """
    if nilai is None or isinstance(nilai, bool):
        return None
    if isinstance(nilai, (int, float)):
        return round(nilai) if nilai == nilai and abs(nilai) != float("inf") else None

    teks = re.sub(r"(?<=\d) (?=\d{3}\b)", "", str(nilai).strip().lower())
    cocok = list(_ANGKA.finditer(teks))
    if not cocok:
        return None
    angka = cocok[-1]  # pada "2 x 10.000", harga ada di posisi terakhir

    bagian = re.split(r"[.,]", angka.group())
    if len(bagian) > 1 and len(bagian[-1]) <= 2:
        bagian = bagian[:-1]  # buang sen, misalnya ",00"
    hasil = int("".join(bagian))

    if re.match(r"\s*(k|rb|ribu)\b", teks[angka.end():]):
        hasil *= 1000
    if re.search(r"(-\s*(rp\.?)?\s*|\(\s*(rp\.?)?\s*)$", teks[: angka.start()]):
        hasil = -hasil
    return hasil


def ke_jumlah(nilai) -> int | None:
    """Ubah kolom jumlah menjadi bilangan bulat. "2 x" -> 2, "1.00" -> 1.

    Barang timbangan seperti "0,535" dihitung sebagai 1 barang.
    """
    if nilai is None or isinstance(nilai, bool):
        return None
    cocok = _ANGKA.search(str(nilai))
    if not cocok:
        return None
    try:
        angka = float(cocok.group().replace(",", "."))
    except ValueError:
        return None
    return int(angka) if angka >= 1 and angka == int(angka) else 1


def rupiah(angka: int | None) -> str:
    """50000 -> "Rp50.000"."""
    if angka is None:
        return "-"
    tanda = "-" if angka < 0 else ""
    return f"{tanda}Rp{abs(angka):,}".replace(",", ".")
