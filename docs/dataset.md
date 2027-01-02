# Dataset

## Sumber

**CORD-v2** berisi 1.000 foto struk dari toko dan restoran di Indonesia: 800 latih, 100 validasi, dan 100 uji. Lisensinya CC BY 4.0, jadi sumbernya wajib dicantumkan.

**Struk sendiri** dikumpulkan kelompok lewat aplikasi, dengan target 20 struk. Bagian ini membuat dataset menjadi kustom dan menguji model pada struk masa kini.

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

## Uji struk sendiri

Kelompok mengumpulkan 20 foto struk masa kini. Model hasil fine-tuning dari data CORD-v2 diuji pada struk ini sebelum struk tersebut dipakai melatih. Jawaban pembanding berasal dari bacaan model yang diperiksa dan dikoreksi manual.

| No | File | Total benar | Menu benar | Pajak benar | Peringatan total | Waktu (detik) |
|---|---|---|---|---|---|---|
| 1 | struk_f4c1bf886b93.jpg | Ya | Ya (7/7) | Ya | Tidak | 6.4 |
| 2 | struk_d58ce4fa35ef.jpg | Ya | Ya (5/5) | Ya | Tidak | 5.9 |
| 3 | struk_bccc8440df4a.jpg | Ya | Ya (6/6) | Ya | Ya | 6.4 |
| 4 | struk_c39cf788648f.jpg | Ya | Ya (5/5) | - | Tidak | 4.0 |
| 5 | struk_302ced418cbf.jpg | Ya | Ya (6/6) | Ya | Tidak | 6.0 |
| 6 | struk_bfcd8b1c5204.jpg | Ya | Ya (13/13) | Ya | Tidak | 7.6 |
| 7 | struk_508fa78689bb.jpg | Ya | Ya (2/2) | - | Tidak | 6.6 |
| 8 | struk_b2c8ef30909b.jpg | Ya | Ya (26/26) | Ya | Tidak | 9.0 |
| 9 | struk_c62b8ee2c1be.jpg | Ya | Ya (5/5) | Ya | Tidak | 4.8 |
| 10 | struk_6c19d8a7e57d.jpg | Ya | Tidak (15/16) | Ya | Ya | 6.1 |
| 11 | struk_37b6ccfadfdc.jpg | Ya | Ya (1/1) | - | Tidak | 4.9 |
| 12 | struk_ee4a030e9a15.jpg | Ya | Ya (3/3) | - | Tidak | 3.9 |
| 13 | struk_246d7572eb08.jpg | Ya | Ya (11/11) | Ya | Ya | 6.8 |
| 14 | struk_35806a8ed14f.jpg | Ya | Ya (2/2) | - | Ya | 6.0 |
| 15 | struk_e9476a831b21.jpg | Ya | Ya (2/2) | - | Ya | 3.8 |
| 16 | struk_34995b315f62.jpg | Ya | Ya (4/4) | Ya | Tidak | 5.1 |
| 17 | struk_1670709499d7.jpg | Ya | Ya (3/3) | - | Tidak | 4.8 |
| 18 | struk_9b1a08c4c610.jpg | Tidak | Tidak (0/4) | - | Tidak | 27.4 |
| 19 | struk_a591de66c2e9.jpg | Ya | Ya (5/5) | - | Ya | 4.0 |
| 20 | struk_2f4371b8ed9f.jpg | Ya | Ya (3/3) | Ya | Tidak | 4.9 |

Dari 20 struk, total terbaca benar pada 19 struk, seluruh menu benar pada 18 struk (124 dari 129 menu), dan pajak benar pada 11 dari 11 struk yang mencantumkannya. Peringatan selisih total muncul pada 6 struk. Kesalahan menu terjadi pada dua struk: satu menu pada struk nomor 10 dan seluruh menu pada struk nomor 18.

Pengujian dengan foto bukan struk berupa pemandangan menunjukkan foto tersebut ditolak dengan peringatan.