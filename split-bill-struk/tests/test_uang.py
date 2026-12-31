import pytest

from splitbill.uang import ke_angka, ke_jumlah, rupiah


@pytest.mark.parametrize(
    "tulisan, hasil",
    [
        ("50.000", 50000), ("75,000", 75000), ("Rp 75.000", 75000), ("Rp. 1.591.600", 1591600),
        ("45.500,00", 45500), ("45,500.00", 45500), ("25k", 25000), ("25 rb", 25000), ("-5.000", -5000),
        ("(5.000)", -5000), ("-Rp5.000", -5000), ("2 x 10.000", 10000), ("@20,000", 20000), ("0", 0),
        ("75 000", 75000), (50000, 50000), (50000.0, 50000), ("GRATIS", None), ("", None),
        (None, None), (True, None),
    ],
)
def test_ke_angka(tulisan, hasil):
    assert ke_angka(tulisan) == hasil


@pytest.mark.parametrize(
    "tulisan, hasil",
    [("2", 2), ("2 x", 2), ("x3", 3), ("1.00", 1), ("0,535", 1), (4, 4), ("12 PCS", 12), (None, None), ("x", None)],
)
def test_ke_jumlah(tulisan, hasil):
    assert ke_jumlah(tulisan) == hasil


def test_rupiah():
    assert rupiah(115500) == "Rp115.500"
    assert rupiah(-2000) == "-Rp2.000"
    assert rupiah(None) == "-"
