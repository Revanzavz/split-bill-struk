import json

import pytest
from PIL import Image

from splitbill.data import baca_struk_sendiri, muat_bagian, simpan_struk_sendiri, susun_dataset
from splitbill.gambar import SISI_MAKS, siapkan_gambar
from splitbill.skema import rapikan, sesuai_skema


def label(n, awalan="Menu"):
    return {"menu": [{"nm": f"{awalan} {i}", "price": "1.000"} for i in range(n)],
            "total": {"total_price": f"{n}.000"}}


def polos(warna, ukuran=(40, 60)):
    return Image.new("RGB", ukuran, warna)


def test_susun_dataset(tmp_path):
    sumber = {
        "train": [
            ("a", polos("red"), label(2)),
            ("b", polos("blue"), label(2, "Lain")),          # gambar sama dengan data uji
            ("c", polos("green"), label(3)),                 # isi sama dengan data uji
            ("d", polos("white"), {"menu": []}),
            ("e", polos("black"), {"menu": [{"nm": "x"}], "total": {"total_price": "1"}}),
            ("f", polos("pink"), {"menu": [{"nm": "x", "price": "1.000"}]}),
        ],
        "test": [("u", polos("blue"), label(1)), ("v", polos("gray"), label(3))],
    }
    s = susun_dataset(sumber, tmp_path)
    assert s["test"]["dipakai"] == 2 and s["train"]["dipakai"] == 1 and s["validation"]["dipakai"] == 0
    assert s["train"]["dibuang"] == {
        "duplikat": 2, "tanpa menu": 1, "semua menu tanpa harga": 1, "tanpa total dan subtotal": 1,
    }
    isi = muat_bagian(tmp_path, "train")
    assert [b["id"] for b in isi] == ["a"] and sesuai_skema(isi[0]["target"])
    assert Image.open(isi[0]["gambar"]).size == (40, 60)
    assert json.loads((tmp_path / "statistik.json").read_text())["train"]["masuk"] == 6


def test_struk_sendiri_bisa_disimpan_ulang(tmp_path):
    for i in range(20):
        simpan_struk_sendiri(polos((i, 0, 0)), rapikan(label(1)), tmp_path)
    simpan_struk_sendiri(polos((3, 0, 0)), rapikan(label(2)), tmp_path)
    semua = [b for bagian in ("train", "test") for b in baca_struk_sendiri(tmp_path, bagian)]
    assert len(semua) == 20
    assert sum(len(b[2]["menu"]) == 2 for b in semua) == 1
    assert list(baca_struk_sendiri(tmp_path, "test")) and list(baca_struk_sendiri(tmp_path, "train"))


def test_folder_struk_sendiri_kosong(tmp_path):
    assert list(baca_struk_sendiri(tmp_path, "train")) == []


@pytest.mark.parametrize("ukuran", [(3000, 4000), (300, 9000)])
def test_gambar_besar_diperkecil(ukuran):
    assert max(siapkan_gambar(polos("red", ukuran)).size) == SISI_MAKS


def test_foto_miring_ditegakkan(tmp_path):
    gambar = polos("red", (100, 50))
    exif = Image.Exif()
    exif[0x0112] = 6
    gambar.save(tmp_path / "a.jpg", exif=exif)
    assert siapkan_gambar(Image.open(tmp_path / "a.jpg")).size == (50, 100)


def test_data_belum_disiapkan(tmp_path):
    with pytest.raises(SystemExit, match="siapkan_data.py"):
        muat_bagian(tmp_path, "test")
