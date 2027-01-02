# Hasil sebelum dan sesudah fine-tuning

## Hasil utama: model GGUF di laptop

Kedua model dijalankan dengan llama-server dalam kuantisasi Q4_K_M, lalu diuji pada 95 struk CORD-v2 yang sama dengan instruksi yang sama.

| Metrik | Sebelum | Sesudah | Selisih |
|---|---:|---:|---:|
| JSON bisa dibaca | 100,0% (95/95) | 100,0% (95/95) | tetap |
| Struktur JSON tepat | 100,0% (95/95) | 100,0% (95/95) | tetap |
| Total benar | 90,4% (85/94) | 97,9% (92/94) | +7,4 poin |
| Pajak benar | 48,8% (20/41) | 97,6% (40/41) | +48,8 poin |
| Service benar | 58,3% (7/12) | 91,7% (11/12) | +33,3 poin |
| Ketepatan menu dan harga (F1) | 86,2% | 91,1% | +4,9 poin |
| Siap dibagi tanpa koreksi | 67,4% (64/95) | 83,2% (79/95) | +15,8 poin |

Angka dalam kurung dihitung kembali dari persentasenya.

![Perbandingan sebelum dan sesudah](gambar/perbandingan.png)

## Pembahasan

Fine-tuning tidak mengubah kemampuan menulis JSON, karena model asli sudah mengikuti struktur yang ditulis di instruksi. Peningkatannya ada pada isi. Pajak yang terbaca benar naik dari 20 menjadi 40 dari 41 struk, dan service naik dari 7 menjadi 11 dari 12 struk. Model hasil fine-tuning lebih tepat menempatkan angka pada field yang sesuai.

Struk yang menu dan totalnya benar semua naik dari 64 menjadi 79 dari 95. Dengan kata lain, struk yang menu atau totalnya masih salah turun dari 31 menjadi 16, atau berkurang sekitar 48%.

## Training

![Kurva loss](gambar/kurva_loss.png)

Loss validasi turun dari sekitar 0,047 menjadi 0,018 dan mendatar setelah langkah ke-175. Tidak ada kenaikan di akhir training, sehingga tidak terlihat tanda overfitting.

## Percobaan hyperparameter

Selain training utama, dua pengaturan lain dicoba dengan data yang sama selama 3 epoch.
Masing-masing hanya mengubah satu hal dari pengaturan utama.

| Percobaan | Rank | Alpha | Learning rate | Loss validasi terendah | Lama training | VRAM tertinggi |
|---|---:|---:|---:|---:|---:|---:|
| r16 (utama) | 16 | 16 | 1e-4 | **0,0178** | 73,9 menit | 10,5 GB |
| r8 | 8 | 16 | 1e-4 | 0,0198 | 30,6 menit* | 9,5 GB |
| r16_lr5e5 | 16 | 16 | 5e-5 | 0,0209 | 88,1 menit | 10,5 GB |

\* Hanya mencakup sesi lanjutan dari checkpoint, sehingga tidak bisa dibandingkan.

Pengaturan utama (rank 16, learning rate 1e-4) dipertahankan karena loss validasinya
paling rendah. Rank 8 memakai VRAM sekitar 1 GB lebih sedikit, tetapi loss-nya lebih tinggi.
Learning rate 5e-5 memberi loss paling tinggi, diduga karena model belajar lebih lambat
sehingga 3 epoch belum cukup.

Perbandingan ini hanya memakai loss validasi dan tiap pengaturan dijalankan satu kali.
Data uji tidak dipakai untuk memilih pengaturan.

Log training: [r16](percobaan/log_training_r16.csv), [r8](percobaan/log_training_r8.csv),
[r16_lr5e5](percobaan/log_training_r16_lr5e5.csv).

## Perbandingan dengan Colab

| Metrik | Colab sebelum | Colab sesudah | Laptop sebelum | Laptop sesudah |
|---|---:|---:|---:|---:|
| Total benar | 93,6% | 95,7% | 90,4% | 97,9% |
| Pajak benar | 70,7% | 97,6% | 48,8% | 97,6% |
| Service benar | 66,7% | 91,7% | 58,3% | 91,7% |
| Menu dan harga (F1) | 85,0% | 93,7% | 86,2% | 91,1% |
| Siap dibagi tanpa koreksi | 67,4% | 85,3% | 67,4% | 83,2% |

Setelah konversi ke GGUF, struk yang siap dibagi turun dari 81 menjadi 79. Kesimpulannya tetap sama di kedua tempat.

Pembacaan pajak model asli lebih rendah di laptop daripada di Colab. Kemungkinan penyebabnya perbedaan kuantisasi dan cara memproses gambar, tetapi ini belum diuji. Karena itu, peningkatan pajak sebaiknya disebut lengkap: 27 poin di Colab dan 49 poin di laptop.

## Foto yang bukan struk

Semua data latih berupa struk, sehingga model tidak pernah belajar menolak foto lain. Saat foto cangkir kopi langsung dibaca, model mengarang "espresso" seharga 10.000 dengan total 10.000. Angkanya cocok satu sama lain, jadi pemeriksaan total tidak bisa menangkapnya.

Karena itu, aplikasi bertanya dulu ke model yang sama: apakah gambar ini struk atau bukan. Jawabannya berupa satu pilihan huruf. Foto yang bukan struk tidak dibaca, tetapi pengguna tetap bisa memaksa membaca kalau pemeriksaannya keliru.

| Foto | Jumlah | Jawaban benar |
|---|---:|---:|
| Struk uji CORD-v2 | 86 | 86 |
| Bukan struk | 30 | 30 |

Foto bukan struk terdiri dari 20 gambar umum (misalnya pemandangan, orang, kucing, dan halaman buku) serta 10 dokumen buatan yang mirip struk (misalnya daftar menu, tiket parkir, dan label harga). Pengujian memakai model GGUF yang sama di CPU. Sembilan struk uji lainnya belum diperiksa.

Batasannya, dokumen buatan itu gambar bersih, bukan foto dari kamera. Invoice, struk luar negeri, dan tangkapan layar e-receipt belum diuji.

## Batasan

- Data uji hanya 95 struk. Service hanya ada di sekitar 12 struk, sehingga satu struk menggeser nilainya sekitar 8 poin.
- "Siap dibagi tanpa koreksi" hanya memeriksa nama menu, harga, dan total. Pajak dan service dinilai terpisah.
- Diskon belum dinilai, sedangkan jumlah porsi hanya diperiksa sebagai tambahan di bagian analisis kesalahan.
- Sebagian label CORD-v2 janggal. Contohnya struk TICKET CP: subtotal, diskon, dan total sama-sama 60.000.
- Semua data uji berasal dari CORD-v2, jadi hasil pada struk masa kini belum terukur.

## Analisis kesalahan

| | Sesudah salah | Sesudah benar | Jumlah |
|---|---:|---:|---:|
| **Sebelum salah** | 13 | 18 | 31 |
| **Sebelum benar** | 3 | 61 | 64 |
| **Jumlah** | 16 | 79 | 95 |

Fine-tuning memperbaiki 18 struk dan memperburuk 3 struk. Perbedaan ini kecil kemungkinannya terjadi karena kebetulan (uji McNemar eksak, p = 0,0015).

### Kesalahan yang mengubah angka: 8 struk

Kedelapan foto sudah diperiksa, dan semuanya memang salah baca model.

| Pola | Struk | Yang terjadi |
|---|---|---|
| Salah memilih baris total | 0071, 0095 | Uang kembalian 22.000 dan uang tunai 62.000 dibaca sebagai total |
| Nama dan harga tidak sebaris | 0085, 0097 | Harga bergeser ke menu berikutnya |
| Judul kategori dianggap menu | 0026, 0074 | "Minuman", "BEVERAGE", dan "FOOD" masuk ke daftar menu |
| Salah baca digit | 0013 | 43.636 dibaca 46.636 pada tulisan pudar |
| Baris kembar terlewat | 0041 | Dua baris Mineral Water yang sama hanya dibaca satu |

### Perbedaan yang tidak mengubah angka: 8 struk

Pada 7 struk, bedanya hanya baris tanpa harga, misalnya topping Rp0 atau catatan "Tidak Pedas". Enam di antaranya terjadi karena model menulis baris yang memang tercetak, sedangkan aturan pembersihan proyek ini membuang topping Rp0 dari label. Pada struk 0040, model memendekkan nama menu yang sangat panjang, tetapi harganya benar.

Kalau beda baris tanpa harga diabaikan pada kedua model, struk siap dibagi naik dari 76,8% (73/95) menjadi 90,5% (86/95). Angka ini dihitung setelah melihat hasil, jadi hanya pelengkap. Metrik utama tetap 67,4% menjadi 83,2%.

### Peran pemeriksaan di aplikasi

Aplikasi memberi peringatan pada semua 8 struk yang angkanya salah. Pengguna akan diminta mencocokkan tabel dengan fotonya sebelum tagihan dibagi. Sebaliknya, 5 dari 79 struk yang bacaannya sesuai label juga diperingatkan. Pada 3 di antaranya, angka di labelnya sendiri memang tidak cocok satu sama lain.

Jumlah porsi belum termasuk metrik utama. Pada menu yang nama dan harganya benar, jumlah porsinya benar 201 dari 203 (99,0%). Kesalahan porsi tidak selalu memicu peringatan, contohnya AYM GR JUN NJAN di struk 0070 yang dibaca 2 porsi, padahal 1.

### Saran perbaikan

1. Simpan topping Rp0 di label supaya aturannya sama dengan isi struk.
2. Tambah data latih yang memuat baris tunai dan kembalian, judul kategori, serta harga di baris terpisah.
3. Masukkan jumlah porsi dan diskon ke metrik sejak awal.

Rincian tiap struk ada di [analisis-kesalahan.md](analisis-kesalahan.md).
