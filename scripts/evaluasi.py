"""Uji satu model lokal pada data uji dan simpan jawabannya.

  python scripts/evaluasi.py sebelum --alamat http://localhost:8081/v1
  python scripts/evaluasi.py sesudah --alamat http://localhost:8080/v1

Kalau terputus, jalankan perintah yang sama. Struk yang sudah selesai akan dilewati.
"""

import argparse
import json
from pathlib import Path

from PIL import Image

from _jalur import AKAR
from splitbill.data import muat_bagian
from splitbill.klien import baca_struk
from splitbill.metrik import nilai_satu, ringkas


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("nama", help="label hasil, misalnya sebelum atau sesudah")
    p.add_argument("--alamat", default="http://localhost:8080/v1")
    p.add_argument("--model", default="split-bill")
    p.add_argument("--data", type=Path, default=AKAR / "data" / "siap")
    p.add_argument("--laporan", type=Path, default=AKAR / "laporan")
    p.add_argument("--batas", type=int, help="uji sebagian saja untuk percobaan cepat")
    p.add_argument("--ulang", action="store_true", help="hapus hasil lama dan mulai dari awal")
    a = p.parse_args()

    a.laporan.mkdir(parents=True, exist_ok=True)
    berkas = a.laporan / f"prediksi_{a.nama}.jsonl"
    if a.ulang:
        berkas.unlink(missing_ok=True)
    selesai = {}
    if berkas.exists():
        baris = berkas.read_text(encoding="utf-8").splitlines()
        selesai = {json.loads(b)["id"]: json.loads(b) for b in baris if b.strip()}

    contoh = muat_bagian(a.data, "test")[: a.batas]
    with berkas.open("a", encoding="utf-8") as keluaran:
        for i, c in enumerate(contoh, 1):
            if c["id"] in selesai:
                continue
            with Image.open(c["gambar"]) as gambar:
                hasil = baca_struk(gambar, a.alamat, a.model)
            selesai[c["id"]] = {"id": c["id"], "jawaban": hasil.teks, "detik": round(hasil.detik, 2)}
            keluaran.write(json.dumps(selesai[c["id"]], ensure_ascii=False) + "\n")
            keluaran.flush()
            print(f"[{i}/{len(contoh)}] {c['id']} {hasil.detik:.1f} detik")

    ringkasan = ringkas([nilai_satu(selesai[c["id"]]["jawaban"], c["target"]) for c in contoh])
    waktu = [selesai[c["id"]].get("detik") for c in contoh]
    if all(w is not None for w in waktu):
        ringkasan["detik_per_struk"] = round(sum(waktu) / len(waktu), 2)
    (a.laporan / f"metrik_{a.nama}.json").write_text(
        json.dumps(ringkasan, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(ringkasan, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
