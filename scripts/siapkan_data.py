"""Unduh CORD-v2, gabungkan dengan struk sendiri, lalu tulis data siap latih.

Contoh: python scripts/siapkan_data.py
"""

import argparse
import json
from itertools import chain
from pathlib import Path

from _jalur import AKAR
from splitbill.data import URUTAN, baca_cord, baca_struk_sendiri, susun_dataset


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tujuan", type=Path, default=AKAR / "data" / "siap")
    p.add_argument("--sendiri", type=Path, default=AKAR / "data" / "struk_sendiri")
    a = p.parse_args()
    sumber = {b: chain(baca_struk_sendiri(a.sendiri, b), baca_cord(b)) for b in URUTAN}
    statistik = susun_dataset(sumber, a.tujuan)
    print(json.dumps(statistik, indent=2, ensure_ascii=False))
    print(f"Tersimpan di {a.tujuan}")


if __name__ == "__main__":
    main()
