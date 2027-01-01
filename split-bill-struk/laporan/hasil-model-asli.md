# Hasil model asli (sebelum fine-tuning)

Ini pengukuran awal di Colab, sebelum training penuh. Hasil akhirnya ada di [hasil-akhir.md](hasil-akhir.md).

Qwen3-VL-2B-Instruct 4-bit diuji di Google Colab pada 95 struk uji CORD-v2 yang lolos pembersihan. Instruksinya sama dengan yang dipakai model hasil fine-tuning.

| Metrik | Nilai | Artinya |
|---|---:|---|
| JSON bisa dibaca | 100,0% | 95 dari 95 jawaban berupa JSON utuh |
| Struktur JSON tepat | 98,9% | 94 dari 95 mengikuti format persis |
| Total benar | 93,6% | 88 dari 94 struk yang punya label total |
| Ketepatan menu dan harga (F1) | 85,0% | Sebagian menu terlewat, berlebih, atau harganya salah |
| Pajak benar | 70,7% | 29 dari 41 struk yang mencantumkan pajak |
| Service benar | 66,7% | Hanya sedikit struk yang mencantumkan service |
| Siap dibagi tanpa koreksi | 67,4% | 64 dari 95 struk benar semua menu dan totalnya |

Jumlah struk dihitung kembali dari persentasenya.

## Bacaan awal

Model asli sudah menguasai format JSON, karena strukturnya ditulis lengkap di instruksi. Kelemahannya ada pada isi: membedakan pajak dan service, serta membaca semua menu dengan harga yang tepat. Sekitar 1 dari 3 struk masih perlu dikoreksi pengguna.

Karena itu, manfaat fine-tuning dinilai terutama dari "siap dibagi tanpa koreksi", F1 menu, dan pajak. Metrik format hampir tidak punya ruang untuk naik.

## Batasan

- Pajak dan service hanya muncul di sebagian struk, sehingga satu struk saja sudah menggeser persentasenya cukup jauh.
- Sebagian kesalahan bisa berasal dari label CORD-v2 atau perbedaan cara melabeli, bukan dari model. Periksa contohnya sebelum menarik kesimpulan.
- Angka akhir untuk laporan diambil dari model GGUF di laptop lewat `scripts/evaluasi.py`, karena itu yang didemokan.
