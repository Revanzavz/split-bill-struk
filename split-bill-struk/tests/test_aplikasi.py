import json
from pathlib import Path

from PIL import Image
from streamlit.testing.v1 import AppTest

APLIKASI = str(Path(__file__).resolve().parents[1] / "app" / "aplikasi.py")


def buka_contoh():
    at = AppTest.from_file(APLIKASI, default_timeout=30).run()
    assert not at.exception
    at.segmented_control[0].set_value("Struk contoh").run()
    assert not at.exception
    return at


def test_halaman_awal():
    at = AppTest.from_file(APLIKASI, default_timeout=30).run()
    assert not at.exception
    next(b for b in at.button if b.label == "Coba dengan struk contoh").click().run()
    assert not at.exception and at.selectbox[0].label == "Pilih contoh"


def nota(at):
    """Data yang dikirim ke lembar nota, atau None kalau tagihan belum tampil."""
    lembar = at.get("bidi_component")
    return json.loads(lembar[0].proto.json) if lembar else None


def tagihan(at):
    return [o["bayar"] for o in (nota(at) or {"orang": []})["orang"]]


def isian(at, nama):
    """Kolom porsi milik satu orang, urut dari menu pertama."""
    return [n for n in at.number_input if n.label == nama]


def buka_makan_bertiga():
    at = buka_contoh()
    at.selectbox[0].set_value("makan_bertiga").run()
    assert any("cocok" in s.value for s in at.success)
    return at


def test_patungan_semua():
    at = buka_makan_bertiga()
    next(b for b in at.button if b.label == "Patungan semua menu").click().run()
    assert not at.exception
    assert tagihan(at) == [38500] * 3
    assert "Total: Rp115.500" in nota(at)["teks"] and nota(at)["total"] == 115500
    next(b for b in at.button if b.label == "Kosongkan").click().run()
    assert not at.exception and tagihan(at) == []


def test_isi_porsi_sampai_tagihan_keluar():
    at = buka_makan_bertiga()
    for nama, menu in (("Andi", 0), ("Budi", 0), ("Citra", 1), ("Andi", 2), ("Budi", 2)):
        isian(at, nama)[menu].set_value(1).run()
    assert tagihan(at) == [] and any("Es Teh" in w.value and "sisa 1" in w.value for w in at.warning)
    isian(at, "Citra")[2].set_value(1).run()
    assert tagihan(at) == [34650, 34650, 46200]


def test_porsi_yang_sudah_diambil_orang_lain_ditolak():
    at = buka_makan_bertiga()
    assert isian(at, "Andi")[0].max == 2
    isian(at, "Andi")[0].set_value(2).run()
    isian(at, "Budi")[0].set_value(1).run()
    assert not at.exception
    assert isian(at, "Budi")[0].value == 0 and isian(at, "Andi")[0].value == 2
    assert any("sudah diambil Andi 2" in w.value for w in at.warning)
    isian(at, "Andi")[0].set_value(1).run()
    isian(at, "Budi")[0].set_value(2).run()
    assert isian(at, "Budi")[0].value == 1


def test_menambah_orang_tidak_menghapus_isian():
    at = buka_makan_bertiga()
    isian(at, "Andi")[0].set_value(2).run()
    next(t for t in at.text_input if t.label.startswith("Nama, pisahkan")).set_value("Andi, Budi, Citra, Dewi, Eka").run()
    assert not at.exception
    assert isian(at, "Andi")[0].value == 2 and len(isian(at, "Eka")) == 3


def test_total_salah_memunculkan_peringatan():
    at = buka_contoh()
    next(n for n in at.number_input if n.label == "Total").set_value(200000).run()
    assert not at.exception
    assert any("lebih besar" in w.value for w in at.warning)
    assert any("Betulkan dulu" in i.value for i in at.info)


def teks_input(at, awalan):
    return next(t for t in at.text_input if t.label.startswith(awalan))


def test_pilihan_patungan_bertahan_saat_orang_bertambah():
    at = buka_makan_bertiga()
    next(c for c in at.checkbox if c.label == "Patungan").check().run()
    at.multiselect[0].set_value(["Andi", "Budi"]).run()
    teks_input(at, "Nama, pisahkan").set_value("Andi, Budi, Dewi").run()
    assert not at.exception and at.multiselect[0].value == ["Andi", "Budi"]
    teks_input(at, "Nama, pisahkan").set_value("Budi, Dewi").run()
    assert not at.exception and at.multiselect[0].value == ["Budi"]


def test_nama_bermasalah_diberi_tahu():
    at = buka_makan_bertiga()
    teks_input(at, "Nama, pisahkan").set_value("Andi, andi, 123").run()
    assert not at.exception
    assert len(isian(at, "Andi")) == 3
    assert sum("sudah ada" in w.value or "tidak memuat huruf" in w.value for w in at.warning) == 2
    teks_input(at, "Nama, pisahkan").set_value(" , ").run()
    assert any("minimal satu nama" in e.value for e in at.error)


def test_persetujuan_selisih_batal_kalau_angka_berubah():
    at = buka_makan_bertiga()
    next(b for b in at.button if b.label == "Patungan semua menu").click().run()
    total = lambda: next(n for n in at.number_input if n.label == "Total")
    total().set_value(200000).run()
    assert tagihan(at) == []
    next(c for c in at.checkbox if "sudah benar" in c.label).check().run()
    assert len(tagihan(at)) == 3
    total().set_value(300000).run()
    assert tagihan(at) == []


def test_diskon_dan_total_tidak_masuk_akal_ditahan():
    at = buka_makan_bertiga()
    next(b for b in at.button if b.label == "Patungan semua menu").click().run()
    next(n for n in at.number_input if n.label == "Diskon").set_value(900000).run()
    assert tagihan(at) == [] and any("Diskon" in e.value for e in at.error)
    next(n for n in at.number_input if n.label == "Diskon").set_value(None).run()
    assert len(tagihan(at)) == 3  # porsi yang sudah diisi tidak hilang


def test_isi_manual_dan_alamat_salah():
    at = AppTest.from_file(APLIKASI, default_timeout=30).run()
    at.segmented_control[0].set_value("Isi manual").run()
    assert not at.exception and any("Belum ada menu" in e.value for e in at.error)
    teks_input(at, "Alamat model hasil").set_value("ftp://salah").run()
    assert not at.exception and any("tidak valid" in e.value for e in at.error)


def test_isi_lembar_nota():
    at = buka_makan_bertiga()
    for nama, menu, n in (("Andi", 0, 2), ("Citra", 1, 1)):
        isian(at, nama)[menu].set_value(n).run()
    [c for c in at.checkbox if c.label == "Patungan"][2].check().run()
    andi, budi, _ = nota(at)["orang"]
    assert andi["baris"][:2] == [["Nasi Goreng", "2 porsi", ""], ["Es Teh", "patungan 3", ""]]
    assert andi["warna"] != budi["warna"]
    assert budi["teks"].startswith("Hai Budi, bagianmu Rp5.775 untuk Es Teh.")


def unggah(server, tmp_path):
    foto = tmp_path / "foto.png"
    Image.new("RGB", (400, 600), "white").save(foto)
    server.jawaban = (Path(APLIKASI).parents[1] / "data/contoh/makan_bertiga.json").read_text()
    at = AppTest.from_file(APLIKASI, default_timeout=30).run()
    teks_input(at, "Alamat model hasil").set_value(server.alamat).run()
    at.file_uploader[0].set_value((foto.name, foto.read_bytes(), "image/png")).run()
    return at


def tekan(at, label):
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception


def test_foto_struk_langsung_dibaca(server_tiruan, tmp_path):
    at = unggah(server_tiruan, tmp_path)
    tekan(at, "Baca struk")
    assert len(server_tiruan.permintaan) == 2 and len(isian(at, "Andi")) == 3


def test_foto_bukan_struk_tidak_dibaca(server_tiruan, tmp_path):
    at = unggah(server_tiruan, tmp_path)
    server_tiruan.jenis = "B. something"
    tekan(at, "Baca struk")
    assert any("bukan struk" in w.value for w in at.warning)
    assert len(server_tiruan.permintaan) == 1 and not isian(at, "Andi")

    tekan(at, "Ini memang struk, tetap baca")
    assert len(server_tiruan.permintaan) == 2 and len(isian(at, "Andi")) == 3
    assert not any("bukan struk" in w.value for w in at.warning)
    isian(at, "Andi")[0].set_value(1).run()
    assert isian(at, "Andi")[0].value == 1  # hasil baca tetap ada setelah interaksi berikutnya
