"""Jalankan model lokal dengan llama-server.

  python scripts/jalankan_model.py          model hasil fine-tuning dari folder model/, port 8080
  python scripts/jalankan_model.py --asli   model asli dari Hugging Face, port 8081
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from _jalur import AKAR

MODEL_ASLI = "unsloth/Qwen3-VL-2B-Instruct-GGUF:Q4_K_M"


def cari_model(folder: Path) -> tuple[Path, Path]:
    """Kembalikan (model bahasa, proyektor gambar) dari berkas GGUF di folder."""
    semua = sorted(folder.glob("*.gguf"))
    proyektor = [f for f in semua if "mmproj" in f.name.lower()]
    bahasa = [f for f in semua if f not in proyektor]
    if len(bahasa) != 1 or len(proyektor) != 1:
        raise SystemExit(
            f"Folder {folder} harus berisi tepat 1 model GGUF dan 1 berkas mmproj.\n"
            f"Ditemukan: {[f.name for f in semua] or 'kosong'}"
        )
    return bahasa[0], proyektor[0]


def susun_perintah(asli: bool, folder: Path, port: int, lapis_gpu: int) -> list[str]:
    perintah = ["llama-server"]
    if asli:
        perintah += ["-hf", MODEL_ASLI]
    else:
        bahasa, proyektor = cari_model(folder)
        perintah += ["-m", str(bahasa), "--mmproj", str(proyektor)]
    return perintah + [
        "--port", str(port), "-c", "4096", "-np", "1", "-ngl", str(lapis_gpu), "--jinja",
    ]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--asli", action="store_true", help="jalankan model sebelum fine-tuning")
    p.add_argument("--folder", type=Path, default=AKAR / "model")
    p.add_argument("--port", type=int)
    p.add_argument("--lapis-gpu", type=int, default=99, help="turunkan kalau VRAM tidak cukup")
    a = p.parse_args()
    perintah = susun_perintah(a.asli, a.folder, a.port or (8081 if a.asli else 8080), a.lapis_gpu)
    if not shutil.which("llama-server"):
        raise SystemExit("llama-server belum terpasang. Di Windows: winget install --id ggml.llamacpp --exact --source winget")
    print(" ".join(perintah))
    try:
        sys.exit(subprocess.run(perintah).returncode)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
