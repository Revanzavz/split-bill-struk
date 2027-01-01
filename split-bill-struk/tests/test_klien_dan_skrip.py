import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

from jalankan_model import cari_model, susun_perintah
from pasang_ollama import isi_modelfile
from splitbill.data import susun_dataset
from splitbill.klien import ModelTidakTersedia, baca_struk, foto_struk
from splitbill.skema import ke_teks, rapikan

SKRIP = Path(__file__).resolve().parents[1] / "scripts"
LABEL = {"menu": [{"nm": "Teh", "price": "5.000"}], "total": {"total_price": "5.000"}}


def test_baca_struk(server_tiruan):
    server_tiruan.jawaban = ke_teks(rapikan(LABEL))
    hasil = baca_struk(Image.new("RGB", (50, 50)), server_tiruan.alamat)
    assert hasil.skema_tepat and hasil.struk["menu"][0]["price"] == 5000
    jalur, isi = server_tiruan.permintaan[0]
    assert jalur == "/v1/chat/completions"
    gambar, teks = isi["messages"][0]["content"]
    assert gambar["image_url"]["url"].startswith("data:image/jpeg;base64,") and teks["type"] == "text"


def test_server_mati_dan_error(server_tiruan):
    with pytest.raises(ModelTidakTersedia, match="tidak bisa dihubungi"):
        baca_struk(Image.new("RGB", (9, 9)), "http://127.0.0.1:9/v1")
    server_tiruan.kode = 500
    with pytest.raises(ModelTidakTersedia, match="500"):
        baca_struk(Image.new("RGB", (9, 9)), server_tiruan.alamat)


def test_cari_model(tmp_path):
    with pytest.raises(SystemExit):
        cari_model(tmp_path)
    (tmp_path / "split.Q4_K_M.gguf").touch()
    (tmp_path / "mmproj-split.gguf").touch()
    assert [f.name for f in cari_model(tmp_path)] == ["split.Q4_K_M.gguf", "mmproj-split.gguf"]
    perintah = susun_perintah(False, tmp_path, 8080, 99)
    assert perintah[0] == "llama-server" and "--mmproj" in perintah
    assert isi_modelfile(*cari_model(tmp_path)).count("FROM ") == 2


def test_evaluasi_sampai_grafik(tmp_path, server_tiruan):
    data, laporan = tmp_path / "data", tmp_path / "laporan"
    susun_dataset(
        {"test": [(str(i), Image.new("RGB", (20, 20), (i, 0, 0)), LABEL) for i in range(3)]}, data
    )

    def jalankan(*argumen):
        return subprocess.run([sys.executable, *map(str, argumen)], capture_output=True, text=True)

    assert "Belum ada" in jalankan(SKRIP / "bandingkan.py", "--laporan", laporan).stderr
    for nama, jawaban in (("sebelum", "maaf"), ("sesudah", ke_teks(rapikan(LABEL)))):
        server_tiruan.jawaban = jawaban
        hasil = jalankan(
            SKRIP / "evaluasi.py", nama, "--alamat", server_tiruan.alamat, "--data", data, "--laporan", laporan
        )
        assert hasil.returncode == 0, hasil.stderr
    assert json.loads((laporan / "metrik_sesudah.json").read_text())["sempurna"] == 1

    # Dijalankan lagi: semua struk sudah selesai, jadi server tidak dihubungi.
    sebelumnya = len(server_tiruan.permintaan)
    jalankan(SKRIP / "evaluasi.py", "sesudah", "--alamat", server_tiruan.alamat, "--data", data, "--laporan", laporan)
    assert len(server_tiruan.permintaan) == sebelumnya

    hasil = jalankan(SKRIP / "bandingkan.py", "--laporan", laporan)
    assert hasil.returncode == 0, hasil.stderr
    assert "| Total benar | 0,0% | 100,0% |" in (laporan / "perbandingan.md").read_text()
    assert (laporan / "gambar" / "perbandingan.png").exists()


@pytest.mark.parametrize(
    "jawaban, hasil", [("A. a", True), ("B. something", False), (" b", False), ("", True), ("{", True)]
)
def test_foto_struk(server_tiruan, jawaban, hasil):
    server_tiruan.jenis = jawaban
    assert foto_struk(Image.new("RGB", (900, 1600)), server_tiruan.alamat) is hasil
    assert server_tiruan.permintaan[0][1]["max_tokens"] == 3
