"""Penyiapan gambar. Dipakai sama persis saat training dan saat aplikasi berjalan."""

from __future__ import annotations

import base64
import io

from PIL import Image, ImageOps

try:  # foto iPhone (HEIC)
    from pillow_heif import register_heif_opener

    register_heif_opener()
except ImportError:
    pass

SISI_MAKS = 1280
SISI_MIN = 200


def buka_foto(berkas) -> Image.Image:
    """Buka foto unggahan dan tegakkan. ValueError berisi pesan yang siap ditampilkan."""
    try:
        gambar = Image.open(berkas)
        gambar.load()
        gambar = ImageOps.exif_transpose(gambar).convert("RGB")
    except Image.DecompressionBombError as galat:
        raise ValueError("Resolusi foto terlalu besar. Perkecil dulu, lalu coba lagi.") from galat
    except (OSError, SyntaxError, ValueError) as galat:
        raise ValueError("Berkas ini rusak atau bukan gambar. Coba foto lain.") from galat
    if min(gambar.size) < SISI_MIN:
        raise ValueError(
            f"Foto terlalu kecil ({gambar.width} x {gambar.height} piksel), jadi tulisannya sulit dibaca. "
            f"Sisi terpendek minimal {SISI_MIN} piksel."
        )
    return gambar


def siapkan_gambar(gambar: Image.Image, sisi_maks: int = SISI_MAKS) -> Image.Image:
    """Tegakkan foto sesuai EXIF, ubah ke RGB, dan perkecil kalau terlalu besar."""
    gambar = ImageOps.exif_transpose(gambar).convert("RGB")
    if max(gambar.size) > sisi_maks:
        gambar.thumbnail((sisi_maks, sisi_maks), Image.Resampling.LANCZOS)
    return gambar


def ke_data_uri(gambar: Image.Image) -> str:
    penampung = io.BytesIO()
    gambar.save(penampung, format="JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(penampung.getvalue()).decode()
