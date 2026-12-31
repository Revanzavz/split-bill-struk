"""Format JSON yang dipakai di seluruh proyek: data latih, evaluasi, dan aplikasi.

Semua kunci selalu ada. Nilai yang tidak tercetak di struk diisi null.
Harga selalu bilangan bulat rupiah.
"""

from __future__ import annotations

import json
import re

from .uang import ke_angka, ke_jumlah

KUNCI_MENU = ("nm", "cnt", "price")
KUNCI_SUBTOTAL = (
    "subtotal_price",
    "discount_price",
    "service_price",
    "tax_price",
    "othersvc_price",
)

PROMPT = """Baca struk belanja pada gambar, lalu tulis isinya sebagai satu objek JSON tanpa teks lain.
Gunakan tepat struktur ini:
{"menu":[{"nm":"nama barang","cnt":1,"price":10000}],"sub_total":{"subtotal_price":null,"discount_price":null,"service_price":null,"tax_price":null,"othersvc_price":null},"total":{"total_price":10000}}
Aturan: price adalah harga total baris itu. Semua harga berupa bilangan bulat tanpa titik, koma, atau Rp. Isi null jika tidak tercetak di struk."""


def _daftar(nilai) -> list:
    if nilai is None:
        return []
    return nilai if isinstance(nilai, list) else [nilai]


def _pertama(nilai):
    """CORD kadang menyimpan satu field sebagai daftar; ambil isi pertamanya."""
    for isi in _daftar(nilai):
        if isi not in (None, ""):
            return isi
    return None


def _gabung(nilai) -> dict:
    """Satukan blok sub_total atau total yang tersimpan sebagai daftar."""
    hasil: dict = {}
    for blok in _daftar(nilai):
        if isinstance(blok, dict):
            for kunci, isi in blok.items():
                hasil.setdefault(kunci, isi)
    return hasil


def _nama(nilai) -> str:
    return " ".join(" ".join(str(n) for n in _daftar(nilai) if n is not None).split())


def rapikan(data) -> dict:
    """Ubah label CORD atau jawaban model menjadi format baku.

    Fungsi ini toleran: "50.000" dan 50000 dianggap sama. Karena itu fungsi yang
    sama dipakai untuk model asli dan model hasil fine-tuning saat evaluasi.
    """
    data = data if isinstance(data, dict) else {}
    menu = []
    for baris in _daftar(data.get("menu")):
        if not isinstance(baris, dict):
            continue
        nama = _nama(baris.get("nm"))
        harga = ke_angka(_pertama(baris.get("price")))
        if nama or harga is not None:
            menu.append({"nm": nama, "cnt": ke_jumlah(_pertama(baris.get("cnt"))), "price": harga})
        # Topping berbayar menjadi baris sendiri supaya jumlah harga tetap cocok.
        for tambahan in _daftar(baris.get("sub")):
            if not isinstance(tambahan, dict):
                continue
            harga_tambahan = ke_angka(_pertama(tambahan.get("price")))
            if harga_tambahan:
                menu.append(
                    {
                        "nm": _nama(tambahan.get("nm")),
                        "cnt": ke_jumlah(_pertama(tambahan.get("cnt"))),
                        "price": harga_tambahan,
                    }
                )

    sub = _gabung(data.get("sub_total"))
    sub_total = {k: ke_angka(_pertama(sub.get(k))) for k in KUNCI_SUBTOTAL}
    if sub_total["discount_price"] is not None:
        sub_total["discount_price"] = abs(sub_total["discount_price"])
    total = _gabung(data.get("total"))
    return {
        "menu": menu,
        "sub_total": sub_total,
        "total": {"total_price": ke_angka(_pertama(total.get("total_price")))},
    }


def ke_teks(data: dict) -> str:
    """JSON satu baris, persis seperti yang dipelajari model."""
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def urai(teks: str) -> dict | None:
    """Ambil objek JSON dari jawaban model, termasuk yang dibungkus ```json."""
    if not teks:
        return None
    teks = re.sub(r"<think>.*?</think>", "", teks, flags=re.S)
    pembaca = json.JSONDecoder()
    for awal in re.finditer(r"[\[{]", teks):
        try:
            hasil, _ = pembaca.raw_decode(teks[awal.start():])
        except json.JSONDecodeError:
            if awal.group() == "{":
                # Objek terluar rusak atau terpotong. Jangan memungut potongan di dalamnya.
                return None
            continue
        return hasil if isinstance(hasil, dict) else None
    return None


def _bulat_atau_null(nilai) -> bool:
    return nilai is None or (isinstance(nilai, int) and not isinstance(nilai, bool))


def sesuai_skema(data) -> bool:
    """Cek ketat: kunci dan tipe harus tepat sama dengan format baku."""
    if not isinstance(data, dict) or set(data) != {"menu", "sub_total", "total"}:
        return False
    menu, sub, total = data["menu"], data["sub_total"], data["total"]
    if not isinstance(menu, list) or not isinstance(sub, dict) or not isinstance(total, dict):
        return False
    if set(sub) != set(KUNCI_SUBTOTAL) or set(total) != {"total_price"}:
        return False
    for baris in menu:
        if not isinstance(baris, dict) or set(baris) != set(KUNCI_MENU):
            return False
        if not isinstance(baris["nm"], str):
            return False
        if not (_bulat_atau_null(baris["cnt"]) and _bulat_atau_null(baris["price"])):
            return False
    return all(map(_bulat_atau_null, sub.values())) and _bulat_atau_null(total["total_price"])
