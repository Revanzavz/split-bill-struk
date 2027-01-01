# Analisis kesalahan

Dari 95 struk uji, 18 membaik dan 3 memburuk setelah fine-tuning (uji McNemar eksak, p = 0,0015).

| Siap dibagi tanpa koreksi | Sebelum | Sesudah |
|---|---:|---:|
| Metrik utama | 67,4% (64/95) | 83,2% (79/95) |
| Tambahan: beda menu Rp0 diabaikan | 76,8% (73/95) | 90,5% (86/95) |

## Penyebab pada 16 struk yang masih salah

Satu struk bisa punya lebih dari satu penyebab.

| Penyebab | Banyak struk |
|---|---:|
| Menu Rp0 tidak ada di label | 7 |
| Harga salah | 3 |
| Nama berbeda | 2 |
| Menu berlebih | 2 |
| Menu Rp0 terlewat | 2 |
| Total salah | 2 |
| Menu terlewat | 1 |

Aplikasi memberi peringatan pada 8 dari 16 struk tersebut.

## Rincian

| Struk | Penyebab | Diperingatkan aplikasi |
|---|---|---|
| cord_test_0008 | Menu Rp0 tidak ada di label: COOKIE DOH SAUCES; Menu Rp0 tidak ada di label: NATA DE COCO | Tidak |
| cord_test_0013 | Harga salah: BASO KUAH: Rp43.636 dibaca Rp46.636 | Ya |
| cord_test_0016 | Menu Rp0 tidak ada di label: LONGAN; Menu Rp0 tidak ada di label: ROASTED ALMOND; Menu Rp0 tidak ada di label: MANGGO | Tidak |
| cord_test_0026 | Nama berbeda: Nasi Cap Cay Porsi B esar dibaca Cap Cay; Menu berlebih: Minuman Rp4.000; Nama berbeda: Fu Yung Hai dibaca Lain-lain; Menu Rp0 terlewat: Teh Tawar - | Ya |
| cord_test_0029 | Menu Rp0 tidak ada di label: -ABURA UDON SPICY; Menu Rp0 tidak ada di label: -KAKE UDON | Tidak |
| cord_test_0040 | Nama berbeda: Bakery Aneka Sisir Banana,Pizza,yoko,Mar mer,Daging,abon,keju,cokelat,dll dibaca Bakery Aneka Sisir | Tidak |
| cord_test_0041 | Menu terlewat: Mineral Water Rp12.987 | Ya |
| cord_test_0070 | Menu Rp0 terlewat: =*LARGE*== -; Menu Rp0 terlewat: =*MEDIUM*= - | Tidak |
| cord_test_0071 | Total salah: Rp198.000 dibaca Rp22.000 | Ya |
| cord_test_0074 | Menu berlebih: BEVERAGE Rp64.000; Menu Rp0 tidak ada di label: DANISH FISH & CHIPS DF; Menu Rp0 tidak ada di label: NEW YORK FISH & CHIPS; Menu berlebih: FOOD Rp214.000 | Ya |
| cord_test_0085 | Harga salah: Sambal Gabus Asin Cb: Rp18.000 dibaca -; Harga salah: Kerupuk Kuah: Rp15.000 dibaca Rp18.000; Harga salah: Ikan Bawal Besa: Rp28.500 dibaca Rp15.000 | Ya |
| cord_test_0089 | Menu Rp0 tidak ada di label: - Pedas sedikit | Tidak |
| cord_test_0095 | Total salah: Rp61.799 dibaca Rp62.000 | Ya |
| cord_test_0096 | Menu Rp0 tidak ada di label: - Tidak Pedas | Tidak |
| cord_test_0097 | Harga salah: BUBUR GO: Rp40.000 dibaca Rp20.000; Harga salah: PUYUH GO: Rp6.000 dibaca Rp40.000 | Ya |
| cord_test_0099 | Menu Rp0 tidak ada di label: PAKET SLICES; Menu Rp0 tidak ada di label: FL Cake - French; Menu Rp0 tidak ada di label: Vanilla SLC; Menu Rp0 tidak ada di label: PAKET SLICES; Menu Rp0 tidak ada di label: FL Cake - Green; Menu Rp0 tidak ada di label: Tea SLC; Menu Rp0 tidak ada di label: PAKET SLICES; Menu Rp0 tidak ada di label: FL Cake - Belgium; Menu Rp0 tidak ada di label: Choco SLC | Tidak |
