import io

import pytest
from PIL import Image

from splitbill.gambar import buka_foto
from splitbill.skema import rapikan
from splitbill.tagihan import periksa_total
from splitbill.validasi import (
    ORANG_MAKS, amankan_struk, baca_nama, periksa_isian, rapikan_alamat, teks_aman,
)


def buat(menu=(("Nasi", 2, 50000),), total=50000, **biaya):
    return rapikan(
        {"menu": [{"nm": n, "cnt": c, "price": h} for n, c, h in menu],
         "sub_total": biaya, "total": {"total_price": total}}
    )


def test_amankan_nilai_mustahil():
    kotor = buat([("Nasi", 2, 10**25), ("Teh", 5000, 5000), ("Es", None, 3000)], -5, tax_price=-500)
    aman, catatan = amankan_struk(kotor)
    assert [m["price"] for m in aman["menu"]] == [None, 5000, 3000]
    assert [m["cnt"] for m in aman["menu"]] == [2, 1, 1]
    assert aman["total"]["total_price"] is None and aman["sub_total"]["tax_price"] is None
    assert len(catatan) == 4
    assert kotor["menu"][0]["price"] == 10**25  # data asli tidak diubah


def test_potongan_per_baris_menjadi_diskon():
    aman, catatan = amankan_struk(buat([("Nasi", 1, 50000), ("Promo", 1, -5000)], 45000))
    assert len(aman["menu"]) == 1 and aman["sub_total"]["discount_price"] == 5000 and len(catatan) == 1
    assert periksa_total(aman).status == "cocok"


def test_struk_wajar_tidak_diubah():
    baik = buat(tax_price=5000, total=55000)
    assert amankan_struk(baik) == (baik, []) and periksa_isian(baik) == ([], [])


@pytest.mark.parametrize(
    "struk, potongan_pesan",
    [
        (buat([]), "Belum ada menu"),
        (buat([("", 1, 5000)]), "Baris 1 belum punya nama"),
        (buat([("Teh", 1, None)]), "Harga Teh belum diisi"),
        (buat([("Air", 1, 0)], 0), "masih nol"),
        (buat(discount_price=60000), "Diskon Rp60.000 melebihi"),
        (buat(tax_price=60000), "Pajak Rp60.000 melebihi"),
        (buat(total=0), "Total tidak boleh nol"),
    ],
)
def test_kesalahan_isian(struk, potongan_pesan):
    salah, _ = periksa_isian(struk)
    assert any(potongan_pesan in s for s in salah)


def test_subtotal_berbeda_hanya_peringatan():
    salah, ingat = periksa_isian(buat(subtotal_price=80000))
    assert not salah and "Subtotal Rp80.000 berbeda" in ingat[0]
    assert periksa_isian(buat(subtotal_price=45000, discount_price=5000, total=45000)) == ([], [])


def test_baca_nama():
    assert baca_nama(" Andi ,Budi;  Citra   Dewi,, ") == (["Andi", "Budi", "Citra Dewi"], [])
    orang, pesan = baca_nama("andi, Andi, 123, " + "A" * 50)
    assert orang == ["andi"] and len(pesan) == 3
    orang, pesan = baca_nama(",".join(f"Orang {chr(65 + i)}" for i in range(ORANG_MAKS + 5)))
    assert len(orang) == ORANG_MAKS and len(pesan) == 1


@pytest.mark.parametrize(
    "tulisan, hasil",
    [
        ("localhost:8080", "http://localhost:8080/v1"),
        (" http://localhost:11434/ ", "http://localhost:11434/v1"),
        ("http://localhost:8080/v1", "http://localhost:8080/v1"),
        ("http://localhost:8080/v1/chat/completions", "http://localhost:8080/v1"),
    ],
)
def test_rapikan_alamat(tulisan, hasil):
    assert rapikan_alamat(tulisan) == hasil


@pytest.mark.parametrize("tulisan", ["", "   ", "ftp://a", "http://", "localhost:abc", "local host:8080", "http://a:99999"])
def test_alamat_tidak_valid(tulisan):
    with pytest.raises(ValueError):
        rapikan_alamat(tulisan)


def test_teks_aman():
    assert teks_aman("Ayam *A* $x$") == r"Ayam \*A\* \$x\$"


def simpan(gambar, **opsi):
    wadah = io.BytesIO()
    gambar.save(wadah, **opsi)
    wadah.seek(0)
    return wadah


def test_buka_foto():
    exif = Image.Exif()
    exif[0x0112] = 6
    assert buka_foto(simpan(Image.new("RGB", (600, 300)), format="JPEG", exif=exif)).size == (300, 600)
    assert buka_foto(simpan(Image.new("RGBA", (300, 300)), format="PNG")).mode == "RGB"
    with pytest.raises(ValueError, match="terlalu kecil"):
        buka_foto(simpan(Image.new("RGB", (100, 900)), format="PNG"))
    with pytest.raises(ValueError, match="bukan gambar"):
        buka_foto(io.BytesIO(b"bukan gambar"))
    utuh = simpan(Image.effect_noise((400, 400), 90), format="JPEG").getvalue()
    with pytest.raises(ValueError, match="rusak"):
        buka_foto(io.BytesIO(utuh[: len(utuh) // 3]))


def test_foto_iphone():
    pytest.importorskip("pillow_heif")
    assert buka_foto(simpan(Image.new("RGB", (400, 500), "white"), format="HEIF")).size == (400, 500)
