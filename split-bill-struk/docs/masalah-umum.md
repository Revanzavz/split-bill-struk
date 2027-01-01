# Masalah umum

## Masalah yang benar-benar ditemui

**`Multiple packages found matching input criteria` saat `winget install llama.cpp`**
Winget menyediakan beberapa versi llama.cpp. Sebutkan ID-nya: `ggml.llamacpp.cuda13` untuk GPU NVIDIA dengan CUDA 13 atau lebih baru, atau `ggml.llamacpp` untuk versi umum.

**`FileNotFoundError: ...data\siap\test.jsonl` saat evaluasi**
Data yang disiapkan di Colab tidak ikut ke laptop. Jalankan `python scripts/siapkan_data.py`. Data uji harus berisi 95 struk supaya sebanding dengan Colab.

**Model asli mendapat 100% saat uji cepat**
Uji cepat hanya memakai 5 struk yang kebetulan mudah. Setelah diukur pada 95 struk, yang siap dibagi hanya 67,4%. Jangan menarik kesimpulan dari contoh yang sedikit.

Bagian berikutnya berisi kemungkinan masalah lain. Tambahkan yang benar-benar kamu temui ke daftar di atas.

## Colab

**`Isi ALAMAT_REPO dengan alamat repo GitHub kamu`**
Ganti `USERNAME` di sel pertama. Kalau repo privat, `git clone` akan gagal. Jadikan publik, atau unggah folder proyek ke `/content/split-bill-struk`.

**`CUDA out of memory` saat training**
Di `configs/latih.yaml`, ubah `batch` menjadi 1 dan `akumulasi_gradien` menjadi 8. Batch efektifnya tetap 8. Restart sesi sebelum mencoba lagi.

**Error setelah mengubah versi library**
Pilih **Runtime**, **Disconnect and delete runtime**, lalu jalankan dari awal. Jangan mencampur versi, karena Unsloth, TRL, dan Transformers saling bergantung.

**Loss `nan` atau melonjak**
Turunkan `learning_rate` menjadi `5.0e-5` dan ganti `NAMA_PERCOBAAN`.

**Pengaturan sudah diubah, tetapi hasilnya sama**
Notebook melanjutkan checkpoint lama kalau `NAMA_PERCOBAAN` tidak diganti.

**`Berkas GGUF tidak lengkap`**
Lihat nama berkas di pesan error. Kalau berkas `mmproj` tidak ada, perbarui Unsloth di sesi baru, muat adapter dari folder `lora` di Drive, lalu ulangi bagian 5.

## Menjalankan model

**`Server tidak bisa dihubungi`**
Pastikan terminal `jalankan_model.py` masih terbuka dan portnya cocok dengan alamat di panel kiri aplikasi.

**`Folder model harus berisi tepat 1 model GGUF dan 1 berkas mmproj`**
Pindahkan model percobaan lain ke folder berbeda.

**VRAM tidak cukup**
Kurangi lapisan di GPU, misalnya `python scripts/jalankan_model.py --lapis-gpu 15`. Nilai 0 berarti model bahasa berjalan di CPU.

**GPU tidak terpakai**
Unduh llama.cpp versi CUDA dari [halaman rilisnya](https://github.com/ggml-org/llama.cpp/releases), lalu tambahkan foldernya ke PATH.

**Ollama gagal memuat model**
Perbarui Ollama. Kalau masih gagal, pakai llama-server.

## Hasil bacaan

**`Foto ini tampaknya bukan struk, jadi tidak dibaca`**
Ganti fotonya. Kalau memang struk, tekan **Ini memang struk, tetap baca**, atau foto ulang dari jarak lebih dekat.

**JSON terpotong**
Struk terlalu panjang. Foto per bagian, atau naikkan `max_tokens` di `src/splitbill/klien.py` dan `-c` di `scripts/jalankan_model.py`.

**Banyak angka salah**
Foto lurus dari atas, cahaya merata, dan struk memenuhi layar. Struk yang luntur memang sulit dibaca.

**Hasil di laptop lebih buruk daripada di Colab**
Bandingkan `metrik_colab_sesudah.json` dengan `metrik_sesudah.json`. Kalau selisihnya besar, coba `kuantisasi_gguf: q8_0`.
