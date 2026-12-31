"""Buat struk contoh (karangan) untuk mencoba aplikasi tanpa model.

Contoh: python scripts/buat_struk_contoh.py
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from _jalur import AKAR

CONTOH = {
    "makan_bertiga": {
        "menu": [
            {"nm": "Nasi Goreng", "cnt": 2, "price": 50000},
            {"nm": "Ayam Bakar", "cnt": 1, "price": 35000},
            {"nm": "Es Teh", "cnt": 3, "price": 15000},
        ],
        "sub_total": {
            "subtotal_price": 100000,
            "discount_price": None,
            "service_price": 5000,
            "tax_price": 10500,
            "othersvc_price": None,
        },
        "total": {"total_price": 115500},
    },
    "kafe_diskon": {
        "menu": [
            {"nm": "Kopi Susu Gula Aren", "cnt": 2, "price": 44000},
            {"nm": "Matcha Latte", "cnt": 1, "price": 28000},
            {"nm": "Kentang Goreng", "cnt": 1, "price": 25000},
            {"nm": "Roti Bakar Cokelat", "cnt": 1, "price": 23000},
        ],
        "sub_total": {
            "subtotal_price": 120000,
            "discount_price": 20000,
            "service_price": None,
            "tax_price": 10000,
            "othersvc_price": None,
        },
        "total": {"total_price": 110000},
    },
}


def _huruf(ukuran: int) -> ImageFont.ImageFont:
    for nama in ("DejaVuSansMono.ttf", "consola.ttf", "Menlo.ttc"):
        try:
            return ImageFont.truetype(nama, ukuran)
        except OSError:
            continue
    return ImageFont.load_default(ukuran)


def gambar_struk(struk: dict, toko: str) -> Image.Image:
    def angka(n: int) -> str:
        return f"{n:,}".replace(",", ".")

    lebar = 34
    garis = "-" * lebar
    baris = [toko.center(lebar), "STRUK CONTOH".center(lebar), "BUKAN BUKTI BAYAR".center(lebar), garis]
    for m in struk["menu"]:
        baris.append(m["nm"])
        kiri = f"  {m['cnt']} x {angka(m['price'] // m['cnt'])}"
        baris.append(kiri + angka(m["price"]).rjust(lebar - len(kiri)))
    baris.append(garis)
    sub = struk["sub_total"]
    for kunci, nama in (
        ("subtotal_price", "Subtotal"),
        ("discount_price", "Diskon"),
        ("service_price", "Service"),
        ("tax_price", "Pajak"),
    ):
        if sub[kunci] is not None:
            isi = ("-" if kunci == "discount_price" else "") + angka(sub[kunci])
            baris.append(nama + isi.rjust(lebar - len(nama)))
    baris.append(garis)
    baris.append("TOTAL" + angka(struk["total"]["total_price"]).rjust(lebar - 5))

    huruf = _huruf(26)
    tinggi_baris = 40
    lebar_teks = int(huruf.getlength("0" * lebar))
    gambar = Image.new("RGB", (lebar_teks + 80, tinggi_baris * len(baris) + 80), "#fdfcf8")
    pena = ImageDraw.Draw(gambar)
    for i, teks in enumerate(baris):
        pena.text((40, 40 + i * tinggi_baris), teks, font=huruf, fill="#23211c")
    return gambar


def main() -> None:
    folder = Path(AKAR / "data" / "contoh")
    folder.mkdir(parents=True, exist_ok=True)
    for (nama, struk), toko in zip(CONTOH.items(), ("WARUNG CONTOH", "KAFE CONTOH")):
        gambar_struk(struk, toko).save(folder / f"{nama}.png")
        (folder / f"{nama}.json").write_text(
            json.dumps(struk, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"{folder / nama}.png")


if __name__ == "__main__":
    main()
