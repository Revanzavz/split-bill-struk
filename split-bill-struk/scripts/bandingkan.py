"""Buat tabel dan grafik sebelum vs sesudah dari hasil scripts/evaluasi.py.

Contoh: python scripts/bandingkan.py
"""

import argparse
import json
from pathlib import Path

from _jalur import AKAR
from splitbill.metrik import NAMA_METRIK


def persen(nilai: float | None) -> str:
    return "-" if nilai is None else f"{nilai * 100:.1f}%".replace(".", ",")


def susun_tabel(sebelum: dict, sesudah: dict) -> str:
    baris = ["| Metrik | Sebelum | Sesudah |", "|---|---:|---:|"]
    baris += [
        f"| {nama} | {persen(sebelum[k])} | {persen(sesudah[k])} |" for k, nama in NAMA_METRIK.items()
    ]
    return "\n".join(baris) + f"\n\nDiuji pada {sesudah['jumlah_struk']} struk.\n"


def gambar_grafik(sebelum: dict, sesudah: dict, tujuan: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    kunci = [k for k in NAMA_METRIK if sebelum[k] is not None and sesudah[k] is not None][::-1]
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, k in enumerate(kunci):
        a, b = sebelum[k] * 100, sesudah[k] * 100
        ax.plot([a, b], [i, i], color="#c9c5bb", lw=3, zorder=1)
        ax.scatter(a, i, color="#8a867c", s=70, zorder=2, label="Sebelum" if i == 0 else None)
        ax.scatter(b, i, color="#0f766e", s=70, zorder=3, label="Sesudah" if i == 0 else None)
    ax.set_yticks(range(len(kunci)), [NAMA_METRIK[k] for k in kunci])
    ax.set_xlim(-3, 103)
    ax.set_xlabel("Persentase pada data uji")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", color="#eeeae0")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2)
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(tujuan, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--laporan", type=Path, default=AKAR / "laporan")
    a = p.parse_args()
    try:
        sebelum, sesudah = (
            json.loads((a.laporan / f"metrik_{n}.json").read_text(encoding="utf-8"))
            for n in ("sebelum", "sesudah")
        )
    except FileNotFoundError as galat:
        raise SystemExit(f"Belum ada {galat.filename}. Jalankan scripts/evaluasi.py dulu.")
    if sebelum["jumlah_struk"] != sesudah["jumlah_struk"]:
        raise SystemExit("Jumlah struk uji berbeda, jadi hasilnya tidak bisa dibandingkan.")
    tabel = susun_tabel(sebelum, sesudah)
    (a.laporan / "perbandingan.md").write_text(tabel, encoding="utf-8")
    gambar_grafik(sebelum, sesudah, a.laporan / "gambar" / "perbandingan.png")
    print(tabel)


if __name__ == "__main__":
    main()
