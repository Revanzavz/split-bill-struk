# Dataset

## Sumber

**CORD-v2** berisi 1.000 foto struk dari toko dan restoran di Indonesia: 800 latih, 100 validasi, dan 100 uji. Lisensinya CC BY 4.0, jadi sumbernya wajib dicantumkan.

**Struk sendiri** dikumpulkan kelompok lewat aplikasi, dengan target 50 sampai 100 struk. Bagian ini membuat dataset menjadi kustom dan menguji model pada struk masa kini.

## Format

Label CORD memakai angka seperti tercetak, misalnya `"75,000"` atau `"Rp 75.000"`, dan field yang kosong dihilangkan. Proyek ini mengubahnya menjadi format yang selalu sama:

- semua kunci selalu ada, dan nilai yang tidak tercetak diisi `null`;
- harga dan jumlah berupa bilangan bulat;
- satu menu saja tetap ditulis sebagai daftar;
- topping berbayar menjadi baris menu sendiri, sedangkan topping Rp0 dibuang. Aturan ini membuat model yang membaca topping Rp0 dengan benar tetap dihitung salah.

Format tetap ini memudahkan aplikasi dan membuat manfaat fine-tuning bisa diukur.

## Pembersihan

| Aturan | Alasan |
|---|---|
| Buang struk tanpa menu | Tidak ada yang bisa dipelajari |
| Buang struk yang semua menunya tanpa harga | Tidak bisa dibagi |
| Buang struk tanpa total dan subtotal | Hasilnya tidak bisa diperiksa |
| Buang gambar yang sama persis | Mencegah pengulangan |
| Buang struk dengan 3 menu atau lebih yang isinya sama persis | Kemungkinan foto ulang struk yang sama |
| Tegakkan foto dan perkecil sampai 1280 piksel | Hemat memori, tulisan tetap terbaca |

Data uji diproses lebih dulu. Kalau ada duplikat, yang dibuang adalah versi data latihnya. Dengan begitu model tidak pernah diuji pada struk yang sudah dilihatnya.

Jumlah struk yang masuk, dipakai, dan dibuang tercatat di `data/siap/statistik.json`.

## Hasil analisis

| Bagian | Masuk | Dipakai | Duplikat | Tanpa total dan subtotal | Tanpa menu atau harga |
|---|---:|---:|---:|---:|---:|
| Latih | 800 | 760 | 26 | 13 | 1 |
| Validasi | 100 | 98 | 1 | 0 | 1 |
| Uji | 100 | 95 | 0 | 4 | 1 |

Rata-rata satu struk berisi 2 sampai 3 menu. Pada sekitar 6% sampai 7% struk, angka di labelnya sendiri tidak cocok dengan total, sehingga sebagian penilaian model ikut terpengaruh.

![Sebaran jumlah menu](../laporan/gambar/sebaran_menu.png)

![Kelengkapan label](../laporan/gambar/kelengkapan_label.png)

Struk sendiri belum ada. Semua data saat ini berasal dari CORD-v2.
