from pathlib import Path

from streamlit.testing.v1 import AppTest

APLIKASI = str(Path(__file__).resolve().parents[1] / "app" / "aplikasi.py")


def buka_contoh():
    at = AppTest.from_file(APLIKASI, default_timeout=30).run()
    assert not at.exception
    at.radio[0].set_value("Struk contoh").run()
    assert not at.exception
    return at


def test_halaman_awal():
    at = AppTest.from_file(APLIKASI, default_timeout=30).run()
    assert not at.exception
    assert any("Pilih foto struk" in i.value for i in at.info)


def test_struk_contoh_bagi_rata():
    at = buka_contoh()
    at.selectbox[0].set_value("makan_bertiga").run()
    assert any("cocok" in s.value for s in at.success)
    next(c for c in at.checkbox if "bagi rata" in c.label).check().run()
    assert not at.exception
    assert [s.value for s in at.subheader if s.value.startswith("Rp")] == ["Rp38.500"] * 3
    assert "Total: Rp115.500" in at.code[0].value


def test_total_salah_memunculkan_peringatan():
    at = buka_contoh()
    next(n for n in at.number_input if n.label == "Total").set_value(200000).run()
    assert not at.exception
    assert any("lebih besar" in w.value for w in at.warning)
    assert any("Betulkan dulu" in i.value for i in at.info)
