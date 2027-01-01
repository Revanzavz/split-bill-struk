# Split Bill Struk

Foto struk makan bareng, lalu tagihan tiap orang langsung keluar. Struk dibaca oleh Qwen3-VL 2B yang di-fine-tune dengan struk Indonesia dan berjalan di laptop sendiri.

Proyek 2 mata kuliah Generative AI: Fine-Tuning Local LLM.

![Tampilan aplikasi dengan struk contoh karangan](docs/gambar/aplikasi.png)

## Cara kerja

```mermaid
flowchart LR
    A[Foto struk] --> B[Qwen3-VL 2B<br>hasil fine-tuning]
    B --> C[JSON<br>menu, harga, pajak, total]
    C --> D[Pengguna memeriksa<br>dan membetulkan]
    D --> E[Python membagi<br>tagihan]
    E --> F[Tagihan tiap orang<br>dan teks WhatsApp]
```

Model hanya bertugas membaca. Semua hitungan dikerjakan kode biasa, sehingga jumlah tagihan selalu sama dengan total struk.

## Coba sekarang, tanpa model

Butuh Python 3.10 atau lebih baru.

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux atau Mac: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/aplikasi.py
```

Pilih **Struk contoh** di aplikasi. Untuk membaca foto sendiri, ikuti [tutorial lengkap](docs/tutorial.md).

## Status

| Bagian | Status |
|---|---|
| Aplikasi, pembagian tagihan, dan skrip evaluasi | Selesai dan lolos tes otomatis |
| Persiapan dan analisis data | [Selesai](docs/dataset.md) |
| Fine-tuning dan konversi GGUF | Selesai di Colab T4 |
| Pengukuran model asli | [Selesai pada 95 struk](laporan/hasil-model-asli.md) |
| Evaluasi sebelum dan sesudah | [Selesai](laporan/hasil-akhir.md): struk siap dibagi naik dari 67,4% menjadi 83,2% |
| Analisis kesalahan | [Selesai](laporan/hasil-akhir.md#analisis-kesalahan) |
| Struk sendiri | Belum dikumpulkan |

## Isi folder

```text
split-bill-struk/
├── app/
│   ├── aplikasi.py          aplikasi Streamlit
│   ├── tampilan/            gaya halaman dan lembar nota
│   └── static/              font Barlow (lisensi OFL)
├── configs/latih.yaml       pengaturan LoRA dan training
├── data/
│   ├── contoh/              struk karangan untuk mencoba aplikasi
│   ├── struk_sendiri/       foto dan label milik kelompok (tidak diunggah)
│   └── siap/                data siap latih, dibuat otomatis (tidak diunggah)
├── docs/                    tutorial, dataset, arsitektur, masalah umum, tugas
├── laporan/                 metrik, tabel, dan grafik hasil
├── model/                   berkas GGUF (tidak diunggah)
├── notebooks/
│   ├── 01_persiapan_data    unduh, bersihkan, analisis
│   ├── 02_finetuning        training di Colab sampai GGUF
│   └── 03_analisis_hasil    analisis kesalahan
├── scripts/                 jalankan model, evaluasi, bandingkan
├── src/splitbill/           kode inti
└── tests/                   tes otomatis
```

## Dokumentasi

- [Tutorial dari awal sampai demo](docs/tutorial.md)
- [Arsitektur dan alasan pilihan teknis](docs/arsitektur.md)
- [Dataset dan aturan pembersihan](docs/dataset.md)
- [Masalah umum dan solusinya](docs/masalah-umum.md)
- [Tugas anggota yang tersisa](docs/tugas-anggota.md)

## Sumber

- Dataset [CORD-v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2) oleh NAVER CLOVA, lisensi CC BY 4.0. Park dkk., *CORD: A Consolidated Receipt Dataset for Post-OCR Parsing*, 2019.
- Model dasar [Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct), lisensi Apache 2.0.
- Pola training mengikuti [notebook Qwen3-VL dari Unsloth](https://github.com/unslothai/notebooks).
