import json

from splitbill.metrik import nilai_satu, ringkas
from splitbill.skema import ke_teks, rapikan

LABEL = rapikan(
    {
        "menu": [{"nm": "Nasi Goreng", "cnt": "2", "price": "50.000"}, {"nm": "Es Teh", "price": "5.000"}],
        "sub_total": {"tax_price": "5.500"},
        "total": {"total_price": "60.500"},
    }
)


def test_jawaban_sempurna():
    n = nilai_satu(ke_teks(LABEL), LABEL)
    assert n["sempurna"] and n["skema_tepat"] and n["pajak_benar"] and n["service_benar"] is None


def test_format_berbeda_tetap_dinilai_adil():
    jawaban = json.dumps(
        {"menu": [{"nm": "NASI GORENG", "price": "Rp50.000"}, {"nm": "Es teh", "price": "5,000"}],
         "total": {"total_price": "60.500"}}
    )
    n = nilai_satu(jawaban, LABEL)
    assert n["json_valid"] and not n["skema_tepat"]
    assert n["total_benar"] and n["cocok"] == 2 and n["pajak_benar"] is False


def test_jawaban_rusak_dan_ringkasan():
    r = ringkas([nilai_satu(ke_teks(LABEL), LABEL), nilai_satu("maaf", LABEL)])
    assert r["json_valid"] == 0.5 and r["total_benar"] == 0.5
    assert abs(r["menu_f1"] - 2 * 2 / (4 + 2)) < 1e-9
    assert r["service_benar"] is None and r["jumlah_struk"] == 2


def test_menu_kembar_tidak_dihitung_dua_kali():
    satu = rapikan({"menu": [{"nm": "Teh", "price": 5000}], "total": {"total_price": 5000}})
    dua = rapikan({"menu": [{"nm": "Teh", "price": 5000}] * 2, "total": {"total_price": 5000}})
    n = nilai_satu(ke_teks(dua), satu)
    assert n["cocok"] == 1 and not n["sempurna"]
