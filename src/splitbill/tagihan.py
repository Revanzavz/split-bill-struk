"""Pemeriksaan total dan pembagian tagihan. Semua hitungan ada di sini, bukan di model."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from .uang import rupiah

TOLERANSI = 100  # pembulatan kasir


@dataclass
class HasilPeriksa:
    status: str  # "cocok", "sudah_termasuk", "selisih", atau "tanpa_total"
    jumlah_menu: int
    total: int
    selisih: int = 0

    @property
    def aman(self) -> bool:
        return self.status in ("cocok", "sudah_termasuk")


@dataclass
class Bagian:
    nama: str
    pesanan: list[str]
    harga_menu: int
    biaya: int  # pajak + service + biaya lain - diskon
    bayar: int


def periksa_total(struk: dict) -> HasilPeriksa:
    """Bandingkan jumlah harga menu dengan total yang tercetak di struk."""
    sub = {k: v or 0 for k, v in struk["sub_total"].items()}
    jumlah = sum(m["price"] or 0 for m in struk["menu"])
    setelah_diskon = jumlah - sub["discount_price"]
    lengkap = setelah_diskon + sub["service_price"] + sub["tax_price"] + sub["othersvc_price"]
    total = struk["total"]["total_price"]
    if total is None:
        return HasilPeriksa("tanpa_total", jumlah, lengkap)
    if abs(total - lengkap) <= TOLERANSI:
        return HasilPeriksa("cocok", jumlah, total, total - lengkap)
    # Banyak struk mencantumkan pajak atau service yang sudah masuk ke harga menu.
    tanpa_pajak = setelah_diskon + sub["service_price"] + sub["othersvc_price"]
    if min(abs(total - tanpa_pajak), abs(total - setelah_diskon)) <= TOLERANSI:
        return HasilPeriksa("sudah_termasuk", jumlah, total)
    return HasilPeriksa("selisih", jumlah, total, total - lengkap)


def jumlah_tersedia(menu: dict) -> int:
    """Banyak porsi yang bisa diambil. Jumlah yang tidak terbaca dianggap 1."""
    return max(menu["cnt"] or 1, 1)


def sisa_porsi(menu: dict, pengambil: dict[str, int]) -> int:
    """Porsi yang belum diambil. Hasil negatif berarti kelebihan."""
    return jumlah_tersedia(menu) - sum(pengambil.values())


def _bulatkan(nilai: list[Fraction], target: int) -> list[int]:
    """Bulatkan ke rupiah tanpa mengubah jumlahnya (metode sisa terbesar)."""
    hasil = [n.numerator // n.denominator for n in nilai]
    urutan = sorted(range(len(nilai)), key=lambda i: nilai[i] - hasil[i], reverse=True)
    for i in urutan[: target - sum(hasil)]:
        hasil[i] += 1
    return hasil


def bagi_tagihan(
    struk: dict,
    orang: list[str],
    porsi: list[dict[str, int]],
    patungan: list[bool] | None = None,
) -> list[Bagian]:
    """Bagi total struk menurut porsi tiap orang.

    porsi[i] berisi porsi tiap orang untuk menu ke-i, misalnya {"Andi": 2, "Budi": 1}.
    Jumlahnya harus sama dengan jumlah di struk. Kalau patungan[i] bernilai True, menu itu
    dimakan bersama, sehingga angkanya hanya menjadi perbandingan pembagian harga.
    Pajak, service, biaya lain, dan diskon dibagi sebanding dengan harga pesanan.
    """
    if not orang or len(set(orang)) != len(orang):
        raise ValueError("Isi minimal satu nama, dan jangan ada nama yang sama.")
    if len(porsi) != len(struk["menu"]):
        raise ValueError("Jumlah baris porsi harus sama dengan jumlah menu.")
    patungan = patungan or [False] * len(porsi)
    if len(patungan) != len(porsi):
        raise ValueError("Jumlah tanda patungan harus sama dengan jumlah menu.")

    harga = {o: Fraction(0) for o in orang}
    pesanan: dict[str, list[str]] = {o: [] for o in orang}
    for menu, bagian, bersama in zip(struk["menu"], porsi, patungan):
        pemesan = {o: bagian.get(o) or 0 for o in orang}
        if any(p < 0 for p in pemesan.values()):
            raise ValueError(f'Porsi "{menu["nm"]}" tidak boleh negatif.')
        jumlah_porsi = sum(pemesan.values())
        if jumlah_porsi == 0:
            if menu["price"]:
                raise ValueError(f'Belum ada yang memesan "{menu["nm"]}".')
            continue
        if not bersama and (sisa := sisa_porsi(menu, pemesan)):
            tersedia = jumlah_tersedia(menu)
            if sisa < 0:
                raise ValueError(f'"{menu["nm"]}" hanya {tersedia} porsi, tetapi diisi {jumlah_porsi}.')
            raise ValueError(f'"{menu["nm"]}" masih sisa {sisa} dari {tersedia} porsi.')
        for o, p in pemesan.items():
            if p:
                harga[o] += Fraction(menu["price"] or 0) * Fraction(p) / Fraction(jumlah_porsi)
                pesanan[o].append(menu["nm"])

    cek = periksa_total(struk)
    if cek.jumlah_menu <= 0:
        raise ValueError("Jumlah harga menu masih nol.")
    if cek.total < 0:
        raise ValueError("Diskon lebih besar daripada tagihannya.")
    menu_bulat = _bulatkan([harga[o] for o in orang], cek.jumlah_menu)
    bayar = _bulatkan([harga[o] * cek.total / cek.jumlah_menu for o in orang], cek.total)
    return [
        Bagian(o, pesanan[o], m, b - m, b) for o, m, b in zip(orang, menu_bulat, bayar)
    ]


def teks_whatsapp(bagian: list[Bagian], judul: str = "Split bill") -> str:
    """Ringkasan siap tempel ke grup WhatsApp."""
    baris = [f"*{judul}*", ""]
    for b in bagian:
        baris.append(f"*{b.nama.replace('*', '')}: {rupiah(b.bayar)}*")
        if b.pesanan:
            baris.append(", ".join(b.pesanan))
        baris.append("")
    baris.append(f"Total: {rupiah(sum(b.bayar for b in bagian))}")
    return "\n".join(baris)


def teks_pribadi(bagian: Bagian) -> str:
    """Pesan singkat untuk dikirim ke satu orang."""
    pesanan = ", ".join(dict.fromkeys(bagian.pesanan))
    teks = f"Hai {bagian.nama}, bagianmu {rupiah(bagian.bayar)} untuk {pesanan}."
    if bagian.biaya > 0:
        teks += " Sudah termasuk pajak dan biaya lain."
    elif bagian.biaya < 0:
        teks += " Sudah dipotong diskon."
    return teks
