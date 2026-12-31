# Struk sendiri

Folder ini terisi otomatis dari aplikasi. Buka foto struk, tekan **Baca struk**, betulkan tabelnya, lalu pilih **Simpan struk ini sebagai data latih**. Kalau model belum ada, tambahkan struk setelah model hasil uji cepat berjalan.

Isinya `gambar/` dan `label.jsonl`. Sekitar 30% struk otomatis masuk ke data uji. Pembagiannya ditentukan dari isi gambar, jadi tidak berubah saat struk baru ditambahkan.

Isi folder ini tidak ikut ke GitHub. Untuk training di Colab, salin foldernya ke Google Drive di `split-bill/struk_sendiri`.

Sebelum memotret, tutup nama pelanggan, nomor telepon, nomor kartu, dan nomor anggota.
