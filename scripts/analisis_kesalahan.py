"""Kelompokkan penyebab struk yang masih salah. Tidak butuh model yang berjalan.

Contoh: python scripts/analisis_kesalahan.py
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from _jalur import AKAR
from splitbill.analisis import cari_penyebab, hanya_menu_gratis, terdeteksi_aplikasi, uji_mcnemar
from splitbill.data import muat_bagian


def baca_jawaban(berkas: Path) -> dict[str, str]:
    if not berkas.exists():
        raise SystemExit(f"{berkas} belum ada. Jalankan scripts/evaluasi.py dulu.")
    baris = berkas.read_text(encoding="utf-8").splitlines()
    return {b["id"]: b["jawaban"] for b in map(json.loads, filter(str.strip, baris))}


def persen(a: int, b: int) -> str:
    return f"{a / b * 100:.1f}% ({a}/{b})".replace(".", ",")


def susun_laporan(sebelum: dict[str, str], sesudah: dict[str, str], label: dict[str, dict]) -> str:
    semua = [i for i in label if i in sebelum and i in sesudah]
    if not semua:
        raise SystemExit("Tidak ada struk yang diuji pada kedua model.")
    sebab = {
        nama: {i: cari_penyebab(jawaban[i], label[i]) for i in semua}
        for nama, jawaban in (("sebelum", sebelum), ("sesudah", sesudah))
    }
    membaik = sum(bool(sebab["sebelum"][i]) and not sebab["sesudah"][i] for i in semua)
    memburuk = sum(not sebab["sebelum"][i] and bool(sebab["sesudah"][i]) for i in semua)
    salah = [i for i in semua if sebab["sesudah"][i]]
    ketahuan = [i for i in salah if terdeteksi_aplikasi(sesudah[i])]
    hitung = Counter(nama for i in salah for nama in dict.fromkeys(n for n, _ in sebab["sesudah"][i]))

    def siap(nama: str, abaikan_gratis: bool) -> int:
        return sum(not p or (abaikan_gratis and hanya_menu_gratis(p)) for p in sebab[nama].values())

    n = len(semua)
    p = uji_mcnemar(membaik, memburuk)
    baris = [
        "# Analisis kesalahan",
        "",
        f"Dari {n} struk uji, {membaik} membaik dan {memburuk} memburuk setelah fine-tuning "
        f"(uji McNemar eksak, p = {f'{p:.4f}'.replace('.', ',')}).",
        "",
        "| Siap dibagi tanpa koreksi | Sebelum | Sesudah |",
        "|---|---:|---:|",
        f"| Metrik utama | {persen(siap('sebelum', False), n)} | {persen(siap('sesudah', False), n)} |",
        f"| Tambahan: beda menu Rp0 diabaikan | {persen(siap('sebelum', True), n)} | {persen(siap('sesudah', True), n)} |",
        "",
        f"## Penyebab pada {len(salah)} struk yang masih salah",
        "",
        "Satu struk bisa punya lebih dari satu penyebab.",
        "",
        "| Penyebab | Banyak struk |",
        "|---|---:|",
        *(f"| {nama} | {jumlah} |" for nama, jumlah in hitung.most_common()),
        "",
        f"Aplikasi memberi peringatan pada {len(ketahuan)} dari {len(salah)} struk tersebut.",
        "",
        "## Rincian",
        "",
        "| Struk | Penyebab | Diperingatkan aplikasi |",
        "|---|---|---|",
    ]
    for i in salah:
        rincian = "; ".join(f"{a}: {b}" for a, b in sebab["sesudah"][i]).replace("|", "/")
        baris.append(f"| {i} | {rincian} | {'Ya' if i in ketahuan else 'Tidak'} |")
    return "\n".join(baris) + "\n"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=AKAR / "data" / "siap")
    p.add_argument("--laporan", type=Path, default=AKAR / "laporan")
    a = p.parse_args()
    sebelum, sesudah = (baca_jawaban(a.laporan / f"prediksi_{n}.jsonl") for n in ("sebelum", "sesudah"))
    label = {c["id"]: c["target"] for c in muat_bagian(a.data, "test")}
    teks = susun_laporan(sebelum, sesudah, label)
    (a.laporan / "analisis-kesalahan.md").write_text(teks, encoding="utf-8")
    print(teks)


if __name__ == "__main__":
    main()
