# Tutorial: dari dataset sampai demo

Tutorial ini mengajak kamu mengulang proyek dari nol. Training berjalan di Google Colab gratis, sedangkan aplikasi berjalan di laptop.

| Langkah | Tempat | Hasil |
|---|---|---|
| 1. Pasang proyek | Laptop | Aplikasi terbuka dengan struk contoh |
| 2. Siapkan data | Laptop | Data latih, validasi, uji, dan grafik analisis |
| 3. Fine-tuning | Colab T4 | Adapter LoRA, kurva loss, model GGUF |
| 4. Jalankan model | Laptop | Aplikasi bisa membaca foto struk |
| 5. Evaluasi | Laptop | Tabel dan grafik sebelum vs sesudah |
| 6. Demo | Laptop | Presentasi |

**Kebutuhan:** Python 3.10 atau lebih baru, Git, akun Google, dan ruang kosong sekitar 10 GB. GPU NVIDIA dengan VRAM 4 GB membantu, tetapi model juga bisa berjalan di CPU dengan lebih lambat.

## 1. Pasang proyek

```bash
git clone https://github.com/USERNAME/split-bill-struk.git
cd split-bill-struk
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
streamlit run app/aplikasi.py
```

Di Linux atau Mac, aktifkan lingkungan dengan `source .venv/bin/activate`.

`pytest` harus menunjukkan semua tes lolos. Setelah aplikasi terbuka, pilih **Struk contoh**, isi porsi tiap orang, lalu lihat tagihannya.

## 2. Siapkan data

Buka `notebooks/01_persiapan_data.ipynb` dan jalankan semua sel. Notebook ini mengunduh CORD-v2, membersihkannya, dan membuat grafik analisis di `laporan/gambar/`.

Tanpa grafik, data juga bisa disiapkan dengan satu perintah:

```bash
python scripts/siapkan_data.py
```

Contoh satu baris data:

```json
{"id":"cord_train_0001","gambar":"gambar/cord_train_0001.jpg","target":{"menu":[{"nm":"Nasi Goreng","cnt":2,"price":50000}],"sub_total":{"subtotal_price":50000,"discount_price":null,"service_price":null,"tax_price":5000,"othersvc_price":null},"total":{"total_price":55000}}}
```

Alasan di balik format dan aturan pembersihannya ada di [dataset.md](dataset.md).

## 3. Fine-tuning di Colab

1. Buka <https://colab.research.google.com>, pilih **File**, **Upload notebook**, lalu unggah `notebooks/02_finetuning.ipynb`.
2. Pilih **Runtime**, **Change runtime type**, **T4 GPU**.
3. Di sel pertama, ganti `USERNAME` dengan nama akun GitHub kamu. Repo harus publik supaya Colab bisa mengambilnya.
4. Biarkan `UJI_CEPAT = True`, lalu pilih **Run all**.

Uji cepat hanya memakai 32 struk. Tujuannya memastikan semua langkah berjalan sampai berkas GGUF terbentuk, bukan menghasilkan model bagus. **Lanjutkan ke langkah 4 dengan model uji cepat ini dulu.** Masalah deployment lebih murah ditemukan sekarang daripada setelah training penuh.

Kalau langkah 4 berhasil, kembali ke Colab, ubah `UJI_CEPAT = False`, lalu pilih **Runtime**, **Restart session and run all**.

Pengaturan training ada di `configs/latih.yaml`:

| Pengaturan | Nilai | Arti |
|---|---|---|
| `rank` dan `alpha` | 16 | Kapasitas adapter LoRA |
| `learning_rate` | 0,0001 | Besar perubahan bobot tiap langkah |
| `epoch` | 3 | Berapa kali seluruh data latih dilewati |
| Batch efektif | 8 | 2 struk x 4 akumulasi gradien |

Selama training, perhatikan `eval_loss`. Nilainya seharusnya turun lalu mendatar. Kalau mulai naik terus, model sedang menghafal. Notebook otomatis memilih checkpoint dengan `eval_loss` terendah.

**Kalau sesi terputus,** jalankan ulang semua sel. Checkpoint dan jawaban uji tersimpan di Drive, jadi prosesnya dilanjutkan.

## 4. Jalankan model di laptop

Unduh dua berkas dari folder `gguf` di Google Drive ke folder `model/`:

```text
model/
├── split-bill-q4_k_m.gguf
└── mmproj-split-bill.gguf
```

### Pilihan A: llama-server (disarankan)

```bash
winget install --id ggml.llamacpp --exact --source winget
python scripts/jalankan_model.py
```

Tunggu sampai server siap di port 8080. Di terminal kedua, jalankan `streamlit run app/aplikasi.py`, unggah foto struk, lalu tekan **Baca struk**.

### Pilihan B: Ollama

```bash
python scripts/pasang_ollama.py
ollama pull qwen3-vl:2b-instruct
```

Di panel kiri aplikasi, isi kedua alamat dengan `http://localhost:11434/v1`. Pakai Ollama versi terbaru, karena versi lama tidak menerima berkas `mmproj` terpisah.

## 5. Evaluasi sebelum dan sesudah

Jalankan satu model bergantian supaya VRAM 4 GB cukup.

**Model asli.** Terminal pertama:

```bash
python scripts/jalankan_model.py --asli
```

Terminal kedua:

```bash
python scripts/evaluasi.py sebelum --alamat http://localhost:8081/v1
```

Setelah selesai, hentikan server dengan Ctrl+C.

**Model hasil fine-tuning.** Terminal pertama:

```bash
python scripts/jalankan_model.py
```

Terminal kedua:

```bash
python scripts/evaluasi.py sesudah --alamat http://localhost:8080/v1
python scripts/bandingkan.py
```

Tambahkan `--batas 5` untuk percobaan singkat. Setelah itu, jalankan evaluasi penuh dengan `--ulang` kalau modelnya diganti, supaya jawaban model lama tidak ikut terpakai.

| Metrik | Arti |
|---|---|
| JSON bisa dibaca | Jawaban berupa JSON yang utuh |
| Struktur JSON tepat | Kunci dan tipe data sama persis dengan format |
| Total, pajak, service benar | Angkanya sama persis dengan label |
| Ketepatan menu dan harga (F1) | Harga sama persis dan nama minimal 80% mirip |
| Siap dibagi tanpa koreksi | Semua nama menu, harga, dan total benar. Pajak dan jumlah porsi tidak ikut dinilai |

Penilaiannya adil untuk model asli. `"50.000"` dan `50000` dianggap sama saat angkanya dibandingkan. Hanya baris "Struktur JSON tepat" yang menuntut format persis.

Kelompokkan penyebab kesalahannya dengan perintah ini. Modelnya tidak perlu berjalan.

```bash
python scripts/analisis_kesalahan.py
```

Lanjutkan dengan `notebooks/03_analisis_hasil.ipynb` untuk mencocokkannya dengan foto struk.

### Hasil

Diuji pada 95 struk dengan model GGUF di laptop:

| Metrik | Sebelum | Sesudah |
|---|---:|---:|
| JSON bisa dibaca | 100,0% | 100,0% |
| Struktur JSON tepat | 100,0% | 100,0% |
| Total benar | 90,4% | 97,9% |
| Pajak benar | 48,8% | 97,6% |
| Service benar | 58,3% | 91,7% |
| Ketepatan menu dan harga (F1) | 86,2% | 91,1% |
| Siap dibagi tanpa koreksi | 67,4% | 83,2% |

![Kurva loss training](../laporan/gambar/kurva_loss.png)

Pembahasan, perbandingan dengan Colab, dan batasannya ada di [hasil akhir](../laporan/hasil-akhir.md).

## 6. Demo

1. Buka tab **Bandingkan model** dan unggah satu struk. Tunjukkan JSON sebelum dan sesudah fine-tuning.
2. Pindah ke tab **Bagi tagihan** dan unggah struk yang sama.
3. Tunjukkan tabel yang bisa dibetulkan dan pemeriksaan totalnya.
4. Isi porsi tiap orang. Coba ambil lebih dari jumlah di struk untuk menunjukkan validasinya.
5. Selesaikan pembagian, lalu tunjukkan tagihan dan teks WhatsApp.

Tab Bandingkan membutuhkan dua model. Di GPU 4 GB, jalankan model asli di CPU:

```bash
python scripts/jalankan_model.py --asli --lapis-gpu 0
```

Siapkan minimal tiga struk yang sudah diuji, dan rekam layar sebagai cadangan.
