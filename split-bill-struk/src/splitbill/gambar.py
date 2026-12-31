"""Penyiapan gambar. Dipakai sama persis saat training dan saat aplikasi berjalan."""

from __future__ import annotations

import base64
import io

from PIL import Image, ImageOps

SISI_MAKS = 1280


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
