# Pembagian tugas kelompok

## Yang sudah selesai

Bagian ini dikerjakan lebih dulu oleh Anggota 3.

| Bagian | Hasil |
|---|---|
| Persiapan data | 760 data latih, 98 validasi, dan 95 uji dari CORD-v2 |
| Fine-tuning | QLoRA rank 16, 3 epoch, kurva loss |
| Deployment | Model GGUF di laptop dan aplikasi Streamlit |
| Evaluasi | Sebelum dan sesudah pada 95 struk, serta analisis kesalahan |
| Dokumen | Kerangka tutorial, arsitektur, dan laporan hasil |

## Yang masih dikerjakan

Semua tugas di bawah belum ada hasilnya. Setiap anggota melakukan commit dari akunnya sendiri, dan hanya mempresentasikan bagian yang memang dikerjakan atau dipahaminya.

### Anggota 1: data

Nama: _(isi)_

- [ ] Mengumpulkan 20 foto struk masa kini, 5 dari tiap anggota, dengan data pribadi ditutup
- [ ] Mencoba semuanya di aplikasi dan mencatat hasilnya dalam tabel: total benar, menu benar, pajak benar, peringatan muncul atau tidak
- [ ] Mencoba 10 foto kamera yang bukan struk, misalnya daftar menu, buku, dan tiket
- [ ] Menulis bagian "Uji struk sendiri" di `docs/dataset.md`

Hasil: satu tabel dan satu paragraf kesimpulan. Struk ini hanya untuk pengujian, jadi model tidak perlu dilatih ulang.

Pertanyaan yang harus bisa dijawab: Dari mana datanya? Mengapa data uji 95, bukan 100? Bagaimana duplikat dicegah masuk ke data latih dan data uji sekaligus?

### Anggota 2: fine-tuning

Nama: _(isi)_

- [ ] Menjalankan notebook 02 di Colab dengan `rank` 8 dan `NAMA_PERCOBAAN = "r8"`
- [ ] Menjalankannya lagi dengan `rank` 16, `learning_rate` 5.0e-5, dan `NAMA_PERCOBAAN = "r16_lr5e5"`
- [ ] Membuat tabel tiga percobaan: pengaturan, loss validasi terendah, lama training, dan VRAM
- [ ] Menulis bagian "Percobaan hyperparameter" di `laporan/hasil-akhir.md`

Ubah `configs/latih.yaml` di folder Colab sebelum menjalankan sel 5. Pilih pengaturan terbaik dari loss validasi, bukan dari hasil data uji.

Pertanyaan yang harus bisa dijawab: Apa beda LoRA dan QLoRA? Apa arti rank dan alpha? Bagaimana tahu model tidak overfitting?

### Anggota 3: deployment dan koordinasi

Nama: _(isi)_

- [ ] Mengundang anggota lain ke repo GitHub dan memeriksa perubahan mereka
- [ ] Mengukur pemakaian VRAM dan lama membaca di laptop demo
- [ ] Mencoba tab Bandingkan model dengan dua model berjalan
- [ ] Menyiapkan tiga struk demo dan rekaman layar sebagai cadangan

Pertanyaan yang harus bisa dijawab: Apa fungsi berkas mmproj? Apa akibat kuantisasi 4-bit? Mengapa pembagian tagihan dihitung Python, bukan model?

### Anggota 4: pengujian dan dokumen

Nama: _(isi)_

- [ ] Mengulang `docs/tutorial.md` dari nol di laptop sendiri dan memperbaiki langkah yang membingungkan
- [ ] Mengambil tangkapan layar tiap langkah dan memasukkannya ke tutorial
- [ ] Mencatat error yang ditemui dan solusinya di `docs/masalah-umum.md`
- [ ] Menyusun slide atau video dari tutorial dan laporan

Pertanyaan yang harus bisa dijawab: Mengapa memakai F1? Apa arti "siap dibagi tanpa koreksi"? Apa kelemahan utama model?

## Pembagian presentasi

| Urutan | Bagian | Penyaji |
|---|---|---|
| 1 | Masalah, dataset, dan pembersihan | Anggota 1 |
| 2 | Model, QLoRA, percobaan, dan kurva loss | Anggota 2 |
| 3 | Arsitektur dan demo langsung | Anggota 3 |
| 4 | Hasil, analisis kesalahan, dan batasan | Anggota 4 |

Semua anggota perlu membaca `README.md`, `docs/arsitektur.md`, dan `laporan/hasil-akhir.md`, lalu berlatih tanya jawab minimal satu kali.
