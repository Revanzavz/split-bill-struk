import random

import pytest

from splitbill.skema import rapikan
from splitbill.tagihan import bagi_tagihan, periksa_total, sisa_porsi, teks_pribadi, teks_whatsapp

ORANG = ["Andi", "Budi", "Citra"]


def buat(menu, total=None, **biaya):
    """Tiap menu berisi (nama, harga) atau (nama, harga, jumlah)."""
    return rapikan(
        {"menu": [dict(zip(("nm", "price", "cnt"), m)) for m in menu], "sub_total": biaya, "total": {"total_price": total}}
    )


CONTOH = buat(
    [("Nasi Goreng", 50000, 2), ("Ayam Bakar", 35000, 1), ("Es Teh", 15000, 3)],
    115500, service_price=5000, tax_price=10500,
)


def test_contoh_makan_bertiga():
    porsi = [{"Andi": 1, "Budi": 1}, {"Citra": 1}, {"Andi": 1, "Budi": 1, "Citra": 1}]
    hasil = bagi_tagihan(CONTOH, ORANG, porsi)
    assert [(b.harga_menu, b.biaya, b.bayar) for b in hasil] == [
        (30000, 4650, 34650), (30000, 4650, 34650), (40000, 6200, 46200),
    ]
    teks = teks_whatsapp(hasil)
    assert "*Citra: Rp46.200*" in teks and "Total: Rp115.500" in teks


@pytest.mark.parametrize(
    "struk, status, total",
    [
        (CONTOH, "cocok", 115500),
        (buat([("A", 11000)], 11000, tax_price=1000), "sudah_termasuk", 11000),
        (buat([("A", 10000)], 15000), "selisih", 15000),
        (buat([("A", 10000)], None, tax_price=1000), "tanpa_total", 11000),
        (buat([("A", 20000)], 15000, discount_price="-5.000"), "cocok", 15000),
        (buat([("A", 10050)], 10000), "cocok", 10000),
    ],
)
def test_periksa_total(struk, status, total):
    cek = periksa_total(struk)
    assert (cek.status, cek.total) == (status, total)


def test_jumlah_bayar_selalu_sama_dengan_total():
    acak = random.Random(7)
    for _ in range(500):
        orang = [f"O{i}" for i in range(acak.randint(1, 7))]
        menu = [(f"M{i}", acak.randint(1, 99999)) for i in range(acak.randint(1, 9))]
        jumlah = sum(h for _, h in menu)
        struk = buat(menu, acak.randint(1, jumlah * 2))
        porsi = [{o: acak.randint(0, 3) for o in orang} for _ in menu]
        for p in porsi:
            p[acak.choice(orang)] = 1
        hasil = bagi_tagihan(struk, orang, porsi, [True] * len(menu))
        assert sum(b.bayar for b in hasil) == struk["total"]["total_price"]
        assert sum(b.harga_menu for b in hasil) == jumlah
        assert all(b.bayar >= 0 for b in hasil)


def test_kesalahan_pengisian():
    satu = buat([("Teh", 5000)], 5000)
    with pytest.raises(ValueError, match="Belum ada yang memesan"):
        bagi_tagihan(satu, ["A"], [{}])
    with pytest.raises(ValueError, match="nama yang sama"):
        bagi_tagihan(satu, ["A", "A"], [{"A": 1}])
    with pytest.raises(ValueError, match="negatif"):
        bagi_tagihan(satu, ["A"], [{"A": -1}])
    with pytest.raises(ValueError, match="nol"):
        bagi_tagihan(buat([("Air", 0)], 5000), ["A"], [{"A": 1}])


def test_porsi_tidak_boleh_melebihi_atau_kurang_dari_struk():
    struk = buat([("Nasi", 50000, 2)], 50000)
    with pytest.raises(ValueError, match="hanya 2 porsi, tetapi diisi 3"):
        bagi_tagihan(struk, ORANG, [{"Andi": 2, "Budi": 1}])
    with pytest.raises(ValueError, match="sisa 1 dari 2"):
        bagi_tagihan(struk, ORANG, [{"Andi": 1}])
    assert [b.bayar for b in bagi_tagihan(struk, ORANG, [{"Andi": 1, "Citra": 1}])] == [25000, 0, 25000]


def test_patungan_boleh_lebih_banyak_orang_daripada_porsi():
    struk = buat([("Pizza", 90000, 1)], 90000)
    satu = [{"Andi": 1, "Budi": 1, "Citra": 1}]
    with pytest.raises(ValueError, match="hanya 1 porsi"):
        bagi_tagihan(struk, ORANG, satu)
    assert [b.bayar for b in bagi_tagihan(struk, ORANG, satu, [True])] == [30000] * 3


def test_jumlah_tidak_terbaca_dianggap_satu():
    struk = buat([("Teh", 5000)], 5000)
    assert sisa_porsi(struk["menu"][0], {"Andi": 1}) == 0


def test_pesan_pribadi_menyesuaikan_biaya():
    pesan = lambda struk: teks_pribadi(bagi_tagihan(struk, ["Andi"], [{"Andi": 1}])[0])
    assert pesan(buat([("Teh", 5000)], 5000)) == "Hai Andi, bagianmu Rp5.000 untuk Teh."
    assert pesan(buat([("Teh", 5000)], 5500, tax_price=500)).endswith("pajak dan biaya lain.")
    assert pesan(buat([("Teh", 5000)], 4000, discount_price=1000)).endswith("dipotong diskon.")
