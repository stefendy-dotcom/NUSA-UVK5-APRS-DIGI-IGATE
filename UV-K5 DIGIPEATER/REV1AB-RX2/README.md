# NUSA UV-K5 V1 DIGI REV1AB-RX2 — WIDE1-1 Fix

**Latest release · 19 December 2026 · YF9UAG**

> Operator confirmed RX2 working on radio hardware after the WIDE1-1 fix. Pengujian di radio oleh pengguna sudah dilaporkan berhasil. Kedua berkas firmware tetap identik dengan build uji RX2 yang dikirim sebelumnya.

## Bahasa Indonesia

### Pembaruan utama

RX1 dapat mendigi WIDE2-1 dan WIDE2-2, tetapi melewatkan WIDE1-1. Pemeriksaan menunjukkan kode pemroses WIDE1-1 sudah ada dan menerima frame, tetapi konfigurasi RX1 mengaktifkan WIDE2 saja. RX2 memperbaiki pemuatan dan penyimpanan konfigurasi, pengaturan mode, pengaturan path, serta aktivasi DIGI pada Standalone.

- WIDE1-1, WIDE2-1 dan WIDE2-2 aktif bersama saat mode n-N.
- Batas penerimaan AX.25 tetap **160 byte sebelum FCS**. Ruang antrean TX tetap 169 byte termasuk FCS dan satu alamat tambahan.
- Validasi FCS, filter paket duplikat, pencegahan loop sendiri dan logika PATH FULL tetap dipertahankan.
- Setelan RF, modem BK4819 dan format EEPROM tidak berubah. Konfigurasi lama dapat dipakai tanpa factory reset.

### Pilih firmware

Khusus Quansheng UV-K5 papan V1 yang sesuai dengan firmware NUSA DIGI REV1AB-RX1. UV-K5 V3 dan iGATE memiliki firmware terpisah.

| Varian | Kegunaan | ID firmware |
|---|---|---|
| [NORMAL](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_NORMAL_TEST.packed.bin) | HT biasa dengan DIGI manual | `NUSA 1ABRX2N` |
| [STANDALONE](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_STANDALONE_TEST.packed.bin) | Radio khusus DIGI dengan autostart | `NUSA 1ABRX2S` |

[Paket lengkap ZIP](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1.zip) · [Checksum SHA-256](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/SHA256SUMS.txt) · [Rilis RX1 untuk pemulihan](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx1)

Nama berkas tetap memuat `TEST` agar sesuai dengan biner yang sudah dikirim dan diuji; tidak ada kompilasi atau perubahan tambahan setelah laporan berhasil.

### Contoh hasil digipeating

Contoh dengan callsign digipeater YF9UAG-3. Tanda * menunjukkan alamat yang telah dipakai.

| Path masuk | Path keluaran |
|---|---|
| WIDE1-1 | YF9UAG-3* |
| WIDE1-1,WIDE2-1 | YF9UAG-3*,WIDE2-1 |
| WIDE1-1,WIDE2-2 | YF9UAG-3*,WIDE2-2 |
| WIDE2-1 | YF9UAG-3* |
| WIDE2-2 | YF9UAG-3*,WIDE2-1 |

### Hasil verifikasi

Pengguna melaporkan RX2 sudah berfungsi baik pada radio tanggal 19 Desember 2026. Varian, jumlah paket dan kondisi RF pengujian lapangan tidak dirinci.

Uji emulator pada kedua biner menggunakan kode ARM asli untuk membaca konfigurasi, mendekode HDLC, memproses path dan membentuk bit TX. Hasil per varian:

- 397 contoh WIDE1-1 tunggal atau gabungan yang dilewati RX1 kini masuk antrean TX dengan path yang benar.
- 274 contoh WIDE2 menghasilkan isi antrean dan bit TX yang identik dengan RX1.
- 10 contoh di atas batas RX 160 byte ditolak.
- Seluruh 256 kemungkinan nilai byte pertama konfigurasi diuji, termasuk penyimpanan, pemuatan ulang, mode dan pemulihan ke RX1.
- Validasi tambahan untuk FCS rusak, frame terpotong, duplikat dan path penuh lulus.

Angka 2.221 frame Dire Wolf dari TNC Test CD pada [RX1](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx1) adalah hasil uji dekoder setelah demodulasi. RX2 mempertahankan kode dekoder tersebut. TNC Test CD tidak diputar ulang untuk RX2, dan belum ada pengukuran kuantitatif sensitivitas RF RX2 atau uji Radtel khusus yang dilaporkan. Lihat [log uji RX2](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/blob/rev1ab-rx2/UV-K5%20DIGIPEATER/REV1AB-RX2/result.log) dan [matriks perbandingan](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/blob/rev1ab-rx2/UV-K5%20DIGIPEATER/REV1AB-RX2/path_tests.csv).

### Pemasangan

1. Simpan konfigurasi dan kalibrasi radio, pastikan papan V1, dan gunakan baterai cukup serta kabel stabil.
2. Pilih salah satu varian RX2. Verifikasi checksum dan flash berkas `.packed.bin` menggunakan prosedur RX1.
3. Periksa callsign, SSID dan frekuensi. Pada Normal pilih DgPeat = n-N. Standalone otomatis aktif, dengan WIDE1 dan WIDE2 tersedia bersamaan.
4. Untuk pemulihan, gunakan varian RX1 yang sama dari folder `base` pada ZIP atau rilis RX1. Cadangan EEPROM tetap perlu disimpan tersendiri.

## English

RX2 fixes WIDE1-1 forwarding on REV1AB-compatible UV-K5 V1 DIGI. RX1's settings code forced WIDE2-only even though its path engine already supported WIDE1-1. RX2 enables both aliases together through configuration load, save, mode and path handlers, and Standalone entry. It retains the RX1 AX.25 160-byte input limit, TX queue capacity, FCS validation, duplicate protection, PATH FULL behavior, RF settings and EEPROM format.

The operator reported successful hardware testing on 19 December 2026. Detailed RF measurements, Radtel-specific results and the tested variant were not supplied. Both release binaries are byte-identical to the previous RX2 test downloads, retaining their original filenames and version identifiers.

Per variant, ARM emulation recovered 397 WIDE1 cases, preserved 274 WIDE2 outputs byte for byte, rejected 10 oversized cases and checked all 256 settings-byte values. The previous 2,221 Dire Wolf events represent RX1 post-demodulation decoder replay. RX2 does not change that decoder, and the CD was not replayed for this update.

Normal supports manual DIGI entry (DgPeat = n-N). Standalone is for automatic startup. Back up settings/calibration, use only the matching V1 DIGI image, and verify the checksum. No factory reset is required for old RX1 settings. The package includes the previous RX1 binaries for rollback.

### Reproduce and verify

The public ZIP includes both RX2 binaries, both RX1 rollback binaries, original test data, this guide, checksums, and an exact-input Python binary patch. Run from its extracted root.

```sh
python3 tools/build_rx2.py base rebuilt
```

The tests use Python 3.10+ with Unicorn 2.1.4. Run without optimization so assertions remain enabled. The script only processes local files, generates a test CSV, and does not connect to a radio.

```sh
python3 tools/test_rx2.py
```

### SHA-256

```text
bc7b0e9c3b0e33b115489720d0b0380f0d120fdd1f184fb5987916b5d090c24a  NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_NORMAL_TEST.packed.bin
96d31061cf841f5bd833d407dfbdabcc0b3e0605e16de0515276066475973cb3  NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_STANDALONE_TEST.packed.bin
```

[LICENSE](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/blob/rev1ab-rx2/LICENSE) · [NOTICE](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/blob/rev1ab-rx2/UV-K5%20DIGIPEATER/NOTICE)
