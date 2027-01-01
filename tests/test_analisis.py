"""Contoh diambil dari struk CORD-v2 yang masih salah setelah fine-tuning."""

import json
import random

from analisis_kesalahan import susun_laporan
from splitbill.analisis import cari_penyebab, hanya_menu_gratis, terdeteksi_aplikasi, uji_mcnemar
from splitbill.metrik import nilai_satu
from splitbill.skema import rapikan


def buat(menu, sub, pajak, total):
    return rapikan({"menu": [{"nm": n, "cnt": 1, "price": h} for n, h in menu],
                    "sub_total": {"subtotal_price": sub, "tax_price": pajak}, "total": {"total_price": total}})


L8 = buat([("[REG] BLACK SAKURA", 45455)], 45455, 4545, 50000)
J8 = json.dumps(buat([("[REG] BLACK SAKURA", 45455), ("COOKIE DOH SAUCES", 0), ("NATA DE COCO", 0)], 45455, 4545, 50000))
L13 = buat([("BASO KUAH", 43636), ("A.MINERAL GELAS", 3000)], 46636, 4664, 51300)
J13 = json.dumps(buat([("BASO KUAH", 46636), ("A.MINERAL GELAS", 3000)], 46636, 4664, 51300))
L16 = buat([("[LG] BLACK SAKURA", 59091), ("IVINERAL WATER (bundling) 5k", 4545)], 63636, 6364, 70000)
J16 = json.dumps(buat([("[ LG ] BLACK SAKURA", 59091), ("LONGAN", 0), ("ROASTED ALMOND", 0), ("MANGGO", 0),
                       ("MINERAL WATER (bundling) 5k", 4545)], 63636, 6364, 70000))


def test_topping_gratis_bukan_salah_baca():
    for jawaban, label, banyak in ((J8, L8, 2), (J16, L16, 3)):
        sebab = cari_penyebab(jawaban, label)
        assert len(sebab) == banyak and hanya_menu_gratis(sebab) and not terdeteksi_aplikasi(jawaban)


def test_harga_salah_baca_diperingatkan_aplikasi():
    assert cari_penyebab(J13, L13) == [("Harga salah", "BASO KUAH: Rp43.636 dibaca Rp46.636")]
    assert terdeteksi_aplikasi(J13)


def test_penyebab_lain():
    label = buat([("Nasi", 10000), ("Teh", 5000)], 15000, None, 15000)
    jawab = lambda *a: json.dumps(buat(*a))
    nama = lambda teks: [n for n, _ in cari_penyebab(teks, label)]
    assert nama("maaf") == ["JSON rusak"]
    assert nama(jawab([("Nasi", 10000)], 15000, None, 12000)) == ["Total salah", "Menu terlewat"]
    assert nama(jawab([("Nasi", 10000), ("Kopi Susu", 5000)], 15000, None, 15000)) == ["Nama berbeda"]
    assert nama(jawab([("Nasi", 10000), ("Teh", 5000), ("Roti", 9000)], 15000, None, 15000)) == ["Menu berlebih"]


def test_selalu_sejalan_dengan_metrik_utama():
    acak = random.Random(3)
    buat_acak = lambda: buat(
        [(acak.choice(["Nasi", "Teh Manis", "Kopi"]), acak.choice([0, 5000, 9000])) for _ in range(acak.randint(1, 3))],
        None, None, acak.choice([5000, 9000]),
    )
    for _ in range(500):
        label, teks = buat_acak(), json.dumps(buat_acak())
        assert (not cari_penyebab(teks, label)) == nilai_satu(teks, label)["sempurna"]


def test_mcnemar_dan_laporan():
    assert round(uji_mcnemar(18, 3), 4) == 0.0015 and uji_mcnemar(0, 0) == 1 and uji_mcnemar(5, 5) == 1
    label = {"a": L8, "b": L13, "c": L16}
    teks = susun_laporan({"a": "x", "b": json.dumps(L13), "c": "x"}, {"a": J8, "b": J13, "c": json.dumps(L16)}, label)
    assert "1 membaik dan 1 memburuk" in teks and "| Harga salah | 1 |" in teks
    assert "peringatan pada 1 dari 2" in teks and "66,7% (2/3)" in teks
