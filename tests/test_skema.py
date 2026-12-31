from splitbill.skema import ke_teks, rapikan, sesuai_skema, urai


def test_rapikan_label_cord():
    hasil = rapikan(
        {
            "menu": {"nm": ["NASI", "GORENG"], "cnt": "2 X", "price": "50,000",
                     "sub": [{"nm": "Telur", "price": "5,000"}, {"nm": "Pedas", "price": "0"}]},
            "sub_total": [{"subtotal_price": "55,000"}, {"discount_price": "-5,000"}],
            "total": [{"total_price": ["50,000"]}, {"cashprice": "100,000"}],
        }
    )
    assert hasil["menu"] == [
        {"nm": "NASI GORENG", "cnt": 2, "price": 50000},
        {"nm": "Telur", "cnt": None, "price": 5000},
    ]
    assert hasil["sub_total"]["discount_price"] == 5000
    assert hasil["sub_total"]["tax_price"] is None
    assert hasil["total"] == {"total_price": 50000}
    assert sesuai_skema(hasil)


def test_rapikan_tahan_data_aneh():
    for aneh in (None, [], "x", {"menu": "x", "total": 3, "sub_total": None}, {"menu": [None, 3]}):
        assert rapikan(aneh)["menu"] == []


def test_rapikan_tidak_berubah_kalau_diulang():
    sekali = rapikan({"menu": [{"nm": "Teh", "price": "5.000"}], "total": {"total_price": "5.000"}})
    assert rapikan(sekali) == sekali


def test_urai():
    assert urai('```json\n{"menu": []}\n```') == {"menu": []}
    assert urai('Berikut hasilnya: {"a": {"b": 1}} semoga membantu') == {"a": {"b": 1}}
    assert urai('<think>{"x":1}</think>{"a":2}') == {"a": 2}
    assert urai('{"menu": [{"nm": "Teh", "price": 5000}, {"nm": "Ko') is None
    assert urai('[{"nm": "Teh"}]') is None
    assert urai("tidak ada") is None
    assert urai("") is None


def test_sesuai_skema_ketat():
    baku = rapikan({"menu": [{"nm": "Teh", "price": "5.000"}]})
    assert sesuai_skema(urai(ke_teks(baku)))
    assert not sesuai_skema({**baku, "toko": "A"})
    assert not sesuai_skema({**baku, "menu": [{"nm": "Teh", "cnt": 1, "price": "5000"}]})
    assert not sesuai_skema(None)
