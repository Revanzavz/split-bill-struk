"""Menyiapkan CORD-v2 dan struk sendiri menjadi data latih, validasi, dan uji."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

from PIL import Image

from .gambar import siapkan_gambar
from .skema import ke_teks, rapikan
from .tagihan import periksa_total

CORD = "naver-clova-ix/cord-v2"
# Data uji diproses lebih dulu, sehingga duplikatnya dibuang dari data latih.
URUTAN = ("test", "validation", "train")


def layak(struk: dict) -> str | None:
    """None kalau struk bisa dipakai. Selain itu, kembalikan alasannya."""
    if not struk["menu"]:
        return "tanpa menu"
    if all(m["price"] is None for m in struk["menu"]):
        return "semua menu tanpa harga"
    if struk["total"]["total_price"] is None and struk["sub_total"]["subtotal_price"] is None:
        return "tanpa total dan subtotal"
    return None


def sidik_gambar(gambar: Image.Image) -> str:
    return hashlib.sha256(repr(gambar.size).encode() + gambar.tobytes()).hexdigest()


def baca_cord(bagian: str):
    """Hasilkan (id, gambar, label mentah) dari Hugging Face."""
    from datasets import load_dataset

    for i, contoh in enumerate(load_dataset(CORD, split=bagian)):
        yield f"cord_{bagian}_{i:04d}", contoh["image"], json.loads(contoh["ground_truth"])["gt_parse"]


def simpan_struk_sendiri(gambar: Image.Image, struk: dict, folder: Path) -> str:
    """Simpan foto dan label yang sudah dikoreksi. Metadata foto (lokasi, dsb.) ikut terbuang."""
    folder = Path(folder)
    (folder / "gambar").mkdir(parents=True, exist_ok=True)
    bersih = siapkan_gambar(gambar)
    sidik = sidik_gambar(bersih)
    nama = f"struk_{sidik[:12]}.jpg"
    # Kira-kira 30% untuk uji. Ditentukan dari isi gambar supaya tidak berubah-ubah.
    bagian = "test" if int(sidik[:8], 16) % 10 < 3 else "train"
    berkas = folder / "label.jsonl"
    lama = []
    if berkas.exists():
        lama = [json.loads(b) for b in berkas.read_text(encoding="utf-8").splitlines() if b.strip()]
    lama = [b for b in lama if b["file"] != nama] + [{"file": nama, "split": bagian, "label": struk}]
    bersih.save(folder / "gambar" / nama, quality=92)
    berkas.write_text("".join(ke_teks(b) + "\n" for b in lama), encoding="utf-8")
    return nama


def baca_struk_sendiri(folder: Path, bagian: str):
    berkas = Path(folder) / "label.jsonl"
    if not berkas.exists():
        return
    for baris in berkas.read_text(encoding="utf-8").splitlines():
        if not baris.strip():
            continue
        isi = json.loads(baris)
        if isi["split"] == bagian:
            with Image.open(Path(folder) / "gambar" / isi["file"]) as gambar:
                gambar.load()
            yield f"sendiri_{Path(isi['file']).stem}", gambar, isi["label"]


def susun_dataset(sumber: dict, tujuan: Path) -> dict:
    """Rapikan, saring, buang duplikat, lalu tulis gambar dan JSONL.

    sumber[bagian] adalah iterable berisi (id, gambar, label mentah).
    """
    tujuan = Path(tujuan)
    (tujuan / "gambar").mkdir(parents=True, exist_ok=True)
    terlihat: set[str] = set()
    statistik = {}
    for bagian in URUTAN:
        dibuang: Counter = Counter()
        baris, masuk, menu, seimbang = [], 0, [], 0
        for id_, gambar, mentah in sumber.get(bagian, ()):
            masuk += 1
            struk = rapikan(mentah)
            alasan = layak(struk)
            if alasan:
                dibuang[alasan] += 1
                continue
            gambar = siapkan_gambar(gambar)
            kunci = {sidik_gambar(gambar)}
            if len(struk["menu"]) >= 3:  # struk pendek bisa kebetulan sama
                kunci.add(ke_teks(struk))
            if kunci & terlihat:
                dibuang["duplikat"] += 1
                continue
            terlihat |= kunci
            lokasi = f"gambar/{id_}.jpg"
            gambar.save(tujuan / lokasi, quality=92)
            menu.append(len(struk["menu"]))
            seimbang += periksa_total(struk).aman
            baris.append({"id": id_, "gambar": lokasi, "target": struk})
        (tujuan / f"{bagian}.jsonl").write_text(
            "".join(ke_teks(b) + "\n" for b in baris), encoding="utf-8"
        )
        statistik[bagian] = {
            "masuk": masuk,
            "dipakai": len(baris),
            "dibuang": dict(dibuang),
            "struk_sendiri": sum(b["id"].startswith("sendiri_") for b in baris),
            "rata_menu": round(sum(menu) / len(menu), 2) if menu else 0,
            "total_cocok": round(seimbang / len(baris), 3) if baris else 0,
        }
    (tujuan / "statistik.json").write_text(
        json.dumps(statistik, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return statistik


def muat_bagian(folder: Path, bagian: str) -> list[dict]:
    folder = Path(folder)
    berkas = folder / f"{bagian}.jsonl"
    if not berkas.exists():
        raise SystemExit(f"{berkas} belum ada. Jalankan dulu: python scripts/siapkan_data.py")
    baris = berkas.read_text(encoding="utf-8").splitlines()
    hasil = [json.loads(b) for b in baris if b.strip()]
    for h in hasil:
        h["gambar"] = str(folder / h["gambar"])
    return hasil
