"""Daftarkan model hasil fine-tuning ke Ollama dengan nama "split-bill".

Contoh: python scripts/pasang_ollama.py
Butuh Ollama versi terbaru, karena berkas mmproj dipasangkan lewat dua baris FROM.
"""

import argparse
import shutil
import subprocess
from pathlib import Path

from _jalur import AKAR
from jalankan_model import cari_model


def isi_modelfile(bahasa: Path, proyektor: Path) -> str:
    return (
        f"FROM ./{bahasa.name}\n"
        f"FROM ./{proyektor.name}\n"
        "TEMPLATE {{ .Prompt }}\n"
        "RENDERER qwen3-vl-instruct\n"
        "PARSER qwen3-vl-instruct\n"
        "PARAMETER temperature 0\n"
        "PARAMETER num_ctx 4096\n"
    )


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--folder", type=Path, default=AKAR / "model")
    p.add_argument("--nama", default="split-bill")
    a = p.parse_args()
    berkas = a.folder / "Modelfile"
    berkas.write_text(isi_modelfile(*cari_model(a.folder)), encoding="utf-8")
    print(f"Modelfile ditulis ke {berkas}")
    if not shutil.which("ollama"):
        raise SystemExit("Ollama belum terpasang. Unduh dari https://ollama.com")
    subprocess.run(["ollama", "create", a.nama, "-f", "Modelfile"], cwd=a.folder, check=True)


if __name__ == "__main__":
    main()
