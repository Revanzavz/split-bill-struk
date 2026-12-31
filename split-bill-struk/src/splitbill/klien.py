"""Menghubungi model lokal lewat API yang kompatibel dengan OpenAI.

llama-server memakai http://localhost:8080/v1, Ollama memakai http://localhost:11434/v1.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import requests
from PIL import Image

from .gambar import ke_data_uri, siapkan_gambar
from .skema import PROMPT, rapikan, sesuai_skema, urai


class ModelTidakTersedia(RuntimeError):
    """Server model tidak menjawab atau mengembalikan error."""


@dataclass
class Bacaan:
    teks: str
    detik: float

    @property
    def mentah(self) -> dict | None:
        return urai(self.teks)

    @property
    def struk(self) -> dict | None:
        return rapikan(self.mentah) if self.mentah is not None else None

    @property
    def skema_tepat(self) -> bool:
        return sesuai_skema(self.mentah)


def cek_server(alamat: str) -> list[str]:
    """Kembalikan nama model yang tersedia di server."""
    try:
        jawaban = requests.get(f"{alamat.rstrip('/')}/models", timeout=5)
        jawaban.raise_for_status()
        return [str(m.get("id", "")) for m in jawaban.json().get("data") or []]
    except (requests.RequestException, ValueError, AttributeError) as galat:
        raise ModelTidakTersedia(f"Tidak ada server model yang menjawab di {alamat}.") from galat


def baca_struk(
    gambar: Image.Image,
    alamat: str = "http://localhost:8080/v1",
    model: str = "split-bill",
    batas_detik: int = 300,
) -> Bacaan:
    isi = {
        "model": model,
        "temperature": 0,
        "max_tokens": 1536,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": ke_data_uri(siapkan_gambar(gambar))}},
                    {"type": "text", "text": PROMPT},
                ],
            }
        ],
    }
    mulai = time.perf_counter()
    try:
        jawaban = requests.post(
            f"{alamat.rstrip('/')}/chat/completions", json=isi, timeout=batas_detik
        )
    except requests.ReadTimeout as galat:
        raise ModelTidakTersedia(
            f"Model belum selesai membaca setelah {batas_detik} detik. Coba foto yang lebih kecil."
        ) from galat
    except requests.RequestException as galat:
        raise ModelTidakTersedia(
            f"Server di {alamat} tidak bisa dihubungi. Pastikan modelnya sudah dijalankan."
        ) from galat
    if not jawaban.ok:
        raise ModelTidakTersedia(f"Server menjawab {jawaban.status_code}: {jawaban.text[:300]}")
    try:
        teks = jawaban.json()["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError) as galat:
        raise ModelTidakTersedia(f"Jawaban server tidak dikenali: {jawaban.text[:300]}") from galat
    return Bacaan(teks, time.perf_counter() - mulai)
