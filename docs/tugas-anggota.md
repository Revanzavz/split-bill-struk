# Tugas anggota yang tersisa

Kerangka proyek (kode, aplikasi, notebook, dan dokumentasi awal) disiapkan lebih dulu oleh satu anggota. Daftar di bawah berisi pekerjaan yang benar-benar masih perlu dilakukan. Isi namanya, lalu centang setelah selesai.

Kontribusi dibuktikan lewat riwayat Git dan tanya jawab. Setiap anggota melakukan commit dari akunnya sendiri dan mempresentasikan bagian yang memang dikerjakannya.

## Anggota 1: data

Nama: _(isi)_

- [ ] Mengoordinasi pengumpulan 50 sampai 100 struk dan memeriksa semua labelnya
- [ ] Menjalankan notebook 01 pada data final
- [ ] Memeriksa minimal 15 struk yang totalnya tidak cocok dan mencatat penyebabnya
- [ ] Mengisi bagian "Hasil analisis" di `docs/dataset.md`

Harus bisa menjawab: Mengapa harga diubah menjadi bilangan bulat? Bagaimana kebocoran data uji dicegah?

## Anggota 2: fine-tuning

Nama: _(isi)_

- [ ] Menjalankan uji cepat, lalu training penuh
- [ ] Menjalankan minimal dua percobaan pembanding, misalnya `rank` 8 atau `learning_rate` 5.0e-5
- [ ] Membuat tabel percobaan: pengaturan, `eval_loss` terbaik, F1, lama training, dan VRAM
- [ ] Menjelaskan kurva loss di `docs/tutorial.md`

Harus bisa menjawab: Apa beda LoRA dan QLoRA? Mengapa checkpoint terakhir belum tentu yang terbaik?

## Anggota 3: deployment

Nama: _(isi)_

- [ ] Menjalankan model GGUF dengan llama-server, lalu mencoba jalur Ollama
- [ ] Mengukur kecepatan baca dan pemakaian VRAM di laptop demo
- [ ] Menguji aplikasi dengan minimal 10 foto struk baru
- [ ] Menambahkan masalah yang ditemui ke `docs/masalah-umum.md`

Harus bisa menjawab: Apa fungsi berkas mmproj? Apa akibat kuantisasi ke 4-bit?

## Anggota 4: evaluasi dan dokumen

Nama: _(isi)_

- [ ] Menjalankan evaluasi sebelum dan sesudah pada seluruh data uji
- [ ] Mengelompokkan penyebab kesalahan dari notebook 03
- [ ] Mengulang tutorial dari nol di laptop lain dan memperbaiki langkah yang tidak jelas
- [ ] Menambahkan tangkapan layar tiap langkah dan mengisi bagian "Hasil"
- [ ] Menyusun slide atau video demo

Harus bisa menjawab: Mengapa memakai F1? Apa arti "siap dibagi tanpa koreksi"?

## Semua anggota

- [ ] Memotret 15 sampai 25 struk
- [ ] Membaca `docs/arsitektur.md` sampai bisa menjelaskan alurnya tanpa catatan
- [ ] Mengikuti minimal satu kali latihan demo
