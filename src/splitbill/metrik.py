"""Penilaian jawaban model terhadap label."""

from __future__ import annotations

import re
from difflib import SequenceMatcher

from .skema import rapikan, sesuai_skema, urai

BATAS_MIRIP = 0.8

NAMA_METRIK = {
    "json_valid": "JSON bisa dibaca",
    "skema_tepat": "Struktur JSON tepat",
    "total_benar": "Total benar",
    "pajak_benar": "Pajak benar",
    "service_benar": "Service benar",
    "menu_f1": "Ketepatan menu dan harga (F1)",
    "sempurna": "Siap dibagi tanpa koreksi",
}


def _sederhana(nama: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", nama.lower()).strip()


def _mirip(a: str, b: str) -> bool:
    return SequenceMatcher(None, _sederhana(a), _sederhana(b)).ratio() >= BATAS_MIRIP


def pasangkan_menu(tebakan: list[dict], label: list[dict]) -> int:
    """Hitung menu yang harganya sama persis dan namanya mirip."""
    sisa = list(label)
    cocok = 0
    for t in tebakan:
        for l in sisa:
            if t["price"] == l["price"] and _mirip(t["nm"], l["nm"]):
                sisa.remove(l)
                cocok += 1
                break
    return cocok


def nilai_satu(teks: str, label: dict) -> dict:
    """Nilai satu jawaban. Field yang tidak ada di label bernilai None dan tidak dihitung."""
    mentah = urai(teks)
    tebakan = rapikan(mentah)
    cocok = pasangkan_menu(tebakan["menu"], label["menu"])
    total = label["total"]["total_price"]

    def sama(kunci: str) -> bool | None:
        benar = label["sub_total"][kunci]
        return None if benar is None else tebakan["sub_total"][kunci] == benar

    total_benar = None if total is None else tebakan["total"]["total_price"] == total
    return {
        "json_valid": mentah is not None,
        "skema_tepat": sesuai_skema(mentah),
        "total_benar": total_benar,
        "pajak_benar": sama("tax_price"),
        "service_benar": sama("service_price"),
        "cocok": cocok,
        "n_tebakan": len(tebakan["menu"]),
        "n_label": len(label["menu"]),
        "sempurna": total_benar is not False
        and cocok == len(tebakan["menu"]) == len(label["menu"]),
    }


def ringkas(nilai: list[dict]) -> dict:
    """Rata-rata seluruh struk. F1 dihitung dari jumlah menu gabungan (micro)."""
    if not nilai:
        raise ValueError("Tidak ada data untuk dinilai.")

    def rata(kunci: str) -> float | None:
        isi = [n[kunci] for n in nilai if n[kunci] is not None]
        return sum(isi) / len(isi) if isi else None

    cocok = sum(n["cocok"] for n in nilai)
    pembagi = sum(n["n_tebakan"] + n["n_label"] for n in nilai)
    hasil = {k: rata(k) for k in NAMA_METRIK if k != "menu_f1"}
    hasil["menu_f1"] = 2 * cocok / pembagi if pembagi else 0.0
    return {"jumlah_struk": len(nilai), **{k: hasil[k] for k in NAMA_METRIK}}
