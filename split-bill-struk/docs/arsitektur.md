# Arsitektur

## Dari data sampai aplikasi

```mermaid
flowchart TB
    subgraph Data
        A[CORD-v2] --> C[Rapikan, saring,<br>buang duplikat]
        B[Struk sendiri] --> C
        C --> D[Latih, validasi, uji]
    end
    subgraph Colab
        D --> E[Qwen3-VL 2B 4-bit<br>+ LoRA]
        E --> F[Gabungkan bobot]
        F --> G[GGUF Q4_K_M<br>+ mmproj]
    end
    subgraph Laptop
        G --> H[llama-server<br>atau Ollama]
        H <-->|API lokal| I[Aplikasi Streamlit]
        I -->|label hasil koreksi| B
    end
```

Aplikasi ikut membantu pengumpulan data. Setiap struk yang dibetulkan pengguna bisa disimpan sebagai data latih berikutnya.

## Pilihan teknis

**Qwen3-VL 2B.** Model ini menerima gambar secara langsung, sehingga tidak perlu OCR terpisah. Versi 4-bit di Ollama berukuran 1,9 GB, jadi masuk akal untuk GPU laptop 4 GB.

**QLoRA.** Bobot asli dimuat dalam 4-bit dan dibekukan. Hanya adapter kecil yang dilatih, sehingga training muat di T4 gratis.

**Loss hanya dari jawaban.** Instruksi selalu sama di setiap contoh. Kalau ikut dihitung, loss terlihat bagus padahal model hanya hafal instruksi.

**Gambar maksimal 1280 piksel.** Angka struk harus tetap terbaca. Pengecilan otomatis bawaan Unsloth dimatikan dengan `resize="max"`, karena bisa mengecilkan gambar sampai tulisannya hilang. Aplikasi memakai fungsi pengolah gambar yang sama dengan data latih.

**Model tidak berhitung.** Model kecil sering salah menjumlah. Kode Python yang membagi pajak, service, dan diskon sebanding dengan harga pesanan. Sisa pembulatan dibagikan per satu rupiah, sehingga jumlah semua tagihan selalu sama dengan total.

**Satu API untuk dua server.** llama-server dan Ollama sama-sama menyediakan API bergaya OpenAI. Aplikasi hanya perlu mengganti alamat.

## Pemeriksaan total

| Keadaan | Yang dilakukan aplikasi |
|---|---|
| Menu + biaya = total | Lanjut |
| Menu saja sudah = total | Lanjut, pajak dianggap sudah termasuk |
| Total tidak terbaca | Total dihitung dari menu dan biaya |
| Tidak cocok | Peringatan, dan pembagian ditahan sampai pengguna memeriksa |

Selisih sampai Rp100 dianggap pembulatan kasir.

## Pemeriksaan isian

Semua aturan ada di `src/splitbill/validasi.py` dan diuji otomatis.

| Isian | Yang diperiksa |
|---|---|
| Foto | Berkas rusak, bukan gambar, terlalu kecil, atau resolusinya berlebihan |
| Jenis foto | Model ditanya dulu apakah ini struk. Kalau bukan, foto tidak dibaca |
| Jawaban model | JSON rusak, tanpa menu, serta angka minus atau tidak masuk akal |
| Menu | Nama dan harga wajib diisi, jumlah 1 sampai 999 |
| Biaya | Diskon, pajak, dan service tidak boleh melebihi harga menu |
| Subtotal | Peringatan kalau berbeda dari jumlah harga menu |
| Nama orang | Tidak boleh kembar, kosong, tanpa huruf, atau lebih dari 25 karakter |
| Alamat model | Dilengkapi otomatis, ditolak kalau tidak valid |

## Pemeriksaan porsi

| Keadaan | Yang dilakukan aplikasi |
|---|---|
| Porsi satu orang melebihi jumlah di struk | Isian tidak menerima angka itu |
| Porsinya sudah diambil orang lain | Isian dikembalikan ke sisa yang tersedia, disertai penjelasan |
| Masih ada porsi tersisa | Tagihan ditahan sampai semua porsi terbagi |
| Menu dimakan bersama | Pilih Patungan, lalu harga dibagi rata untuk peserta |

Pemeriksaan yang sama juga ada di `bagi_tagihan`, sehingga hitungan tetap aman walaupun dipanggil tanpa aplikasi. Jumlah yang tidak terbaca dianggap 1 porsi.

## Tampilan dan interaksi

Tagihan tiap orang ditampilkan seperti nota rangkap. Warna kertas menandai orang yang sama di langkah 2 dan 3.

| Tindakan | Tanggapan aplikasi |
|---|---|
| Model membaca struk | Garis pemindai bergerak di foto, lalu muncul jumlah menu yang terbaca |
| Porsi menu habis terbagi | Garis kiri kartu menjadi hijau dan bilah kemajuan bertambah |
| Mengambil porsi yang sudah habis | Angka dikembalikan dan alasannya ditampilkan |
| Tagihan berubah | Nominal bergerak dari angka lama ke angka baru |
| Tombol Salin ditekan | Teks langsung tersalin dan tombol berubah menjadi "Tersalin" |

Gerakan dimatikan otomatis kalau perangkat memakai pengaturan kurangi animasi. Font disimpan di proyek, sehingga tampilannya tidak berubah saat demo tanpa internet.

## Batasan

- Diskon per barang dan menu yang dibatalkan belum punya tempat di format JSON.
- Barang timbangan dihitung sebagai satu barang.
- Nama toko dan tanggal tidak dibaca, karena tidak ada di label CORD-v2.
