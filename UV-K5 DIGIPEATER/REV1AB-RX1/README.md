# NUSA UV-K5 V1 DIGI REV1AB-RX1

**Firmware uji untuk Quansheng UV-K5 papan V1 • 18 Desember 2026 • YF9UAG**

> **Khusus DIGI V1.** Gunakan hanya pada radio yang cocok dengan NUSA DIGI REV1AB. UV-K5 V3 dan iGATE memakai firmware terpisah. RX1 dibuat dari REV1AB dan tidak menyertakan perubahan AGC dari REV1AG. Pengujian fisik dengan radio dan beacon Radtel masih diperlukan.

## Pilih satu firmware

| Unduh | Kapan dipakai | ID firmware |
|---|---|---|
| [NORMAL](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx1/NUSA_UVK5_V1_DIGI_REV1AB_RX1_NORMAL_TEST.packed.bin) | Radio juga dipakai sebagai HT biasa. Masuk ke DIGI secara manual. | `NUSA 1ABRX1N` |
| [STANDALONE](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx1/NUSA_UVK5_V1_DIGI_REV1AB_RX1_STANDALONE_TEST.packed.bin) | Radio khusus digipeater. DIGI otomatis berjalan saat dinyalakan. | `NUSA 1ABRX1S` |

[Paket ZIP dengan cadangan REV1AB](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx1/NUSA_UVK5_V1_DIGI_REV1AB_RX1_TEST.zip) · [SHA-256](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx1/SHA256SUMS.txt) · [Data uji dan skrip pembuatan](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/tree/rev1ab-rx1/UV-K5%20DIGIPEATER/REV1AB-RX1)

## Apa yang diperbaiki

REV1AB melewatkan frame APRS yang panjang meskipun FCS-nya benar. RX1 menaikkan batas penerimaan AX.25 dari **92 menjadi 160 byte sebelum FCS**. Alamat, path, kontrol, PID, dan isi paket ikut dihitung. Ruang untuk teks pesan bergantung pada panjang bagian lain.

RX1 menyediakan ruang untuk flag penutup HDLC dan memisahkan antrean TX. Satu alamat tambahan 7 byte dan FCS 2 byte kini muat bersama frame maksimum, hingga 169 byte saat diteruskan. Frame yang terlalu panjang ditolak utuh. Pemeriksaan FCS, aturan path, penolakan duplikat, pengaturan RF dan modem BK4819 tetap seperti REV1AB.

## Hasil uji dekoder / Decoder results

WA8LMF TNC Test CD v2 · Dire Wolf 1.8.1 · Bell 202 1200 baud · `atest -B 1200 -P E+ -F 0 -h` · tanpa koreksi bit / bit correction off

| Trek / Track | REV1AB¹ | RX1 Normal | RX1 Standalone | Dire Wolf |
|---|---:|---:|---:|---:|
| 01 · Traffic | 785 | 1014 | 1014 | 1014 |
| 02 · De-emphasis | 774 | 1000 | 1000 | 1000 |
| 03 · Mic-E | 100 | 100 | 100 | 100 |
| 04 · Drive test | 107 | 107 | 107 | 107 |
| 05–07 · Calibration | 0 | 0 | 0 | 0 |
| **Total** | **1766** | **2221** | **2221** | **2221** |

¹ Kedua varian REV1AB asli memberi hasil yang sama. Both original variants produced the same counts.

Kode ARM dari masing-masing firmware dijalankan di emulator. Masukannya berupa potongan bit hasil demodulasi Dire Wolf dengan batas frame yang sudah diketahui. Hasil identik dari sembilan keluaran E+ digabung berdasarkan waktu dan isi. Setiap kemunculan dihitung, termasuk pengulangan antartrek. **Angka ini mengukur dekoder setelah demodulasi. Sensitivitas RF, sinkronisasi BK4819 dan penerimaan langsung dari Radtel belum diukur.**

- Kedua varian RX1 mempertahankan seluruh hasil lama. Ada **455 frame tambahan**, semuanya di atas 92 byte. Isinya cocok byte demi byte dengan Dire Wolf.
- Dalam uji terpisah per frame, **428 → 514** masuk antrean DIGI. Riwayat duplikat dan jeda TX direset antarcontoh. Tidak ada pancaran RF selama uji.
- Seluruh **1.176** contoh dengan FCS rusak ditolak. Pada uji batas, frame valid 24–160 byte diterima dan 161–170 byte ditolak.
- Dire Wolf membaca kembali **518 dari 518** frame dari audio AFSK sintetis hasil bit TX firmware, termasuk empat uji panjang maksimum.

## Pemasangan dan pemulihan

1. Pastikan papan V1 dan simpan cadangan konfigurasi serta kalibrasi radio. Gunakan baterai cukup dan kabel yang stabil.
2. Cocokkan SHA-256. Pilih satu berkas `.packed.bin` RX1 dengan prosedur flash REV1AB yang biasa dipakai. Ekstrak ZIP dahulu jika memakai paket lengkap.
3. Periksa callsign, SSID, frekuensi, path dan mode DIGI. Uji penerimaan dahulu dengan pemancaran ulang dimatikan. Untuk uji Radtel, rekam paket pendek dan panjang dari transmisi yang sama di radio dan Dire Wolf.
4. Untuk kembali ke firmware awal, pilih varian yang sama di folder `02_ROLLBACK_REV1AB` atau [rilis asli REV1AB](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab). Berkas firmware tidak memulihkan EEPROM atau kalibrasi.

## English

**Test firmware for REV1AB-compatible Quansheng UV-K5 V1 DIGI radios only.** V3 and iGATE use different firmware. This build uses the original REV1AB baseline and leaves its RF settings unchanged. It does not include the separate REV1AG AGC changes.

Choose **[Normal](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx1/NUSA_UVK5_V1_DIGI_REV1AB_RX1_NORMAL_TEST.packed.bin)** for manual DIGI entry on a handheld or **[Standalone](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx1/NUSA_UVK5_V1_DIGI_REV1AB_RX1_STANDALONE_TEST.packed.bin)** for automatic DIGI startup. Back up settings and calibration, verify the checksum and flash one matching RX1 `.packed.bin`. Check callsign, SSID, frequency and path before enabling retransmission. The ZIP includes the matching original REV1AB images for rollback.

The receive limit rises from **92 to 160 AX.25 bytes before FCS**, including addresses, path, control, PID and information. A separate TX queue fits one extra hop and the two FCS bytes, up to 169 bytes. The decoder rejects oversized frames and preserves FCS checks, path handling and duplicate suppression.

In ARM emulation, both variants matched all **2,221** Dire Wolf frame events, up **455** from REV1AB. The test replayed isolated, flag-delimited bits from the same nine Dire Wolf E+ slicers. Matching events were merged across slicers and repeats across tracks were counted. **This measures post-demodulation decoding only.** Hardware timing, RF sensitivity and reception from a Radtel radio remain untested. Isolated queue decisions rose from 428 to 514. All 1,176 bad-FCS samples were rejected. Dire Wolf decoded 518/518 synthetic TX audio cases byte for byte.

## Reproduksi biner / Rebuilding the binaries

Skrip Python memeriksa SHA-256 dua biner asli REV1AB, menerapkan perubahan pada biner ARM dan memeriksa CRC kemasan. Dari folder utama ZIP, jalankan perintah berikut untuk membuat ulang kedua varian.

The Python 3 script checks the original REV1AB hashes, patches the exact ARM images and verifies the packed CRC. Run from the extracted ZIP. It writes files only and never connects to a radio.

```sh
python3 03_TEST/build_rx1.py 02_ROLLBACK_REV1AB rebuilt
```

[LICENSE](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/blob/rev1ab-rx1/LICENSE) · [NOTICE](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/blob/rev1ab-rx1/UV-K5%20DIGIPEATER/NOTICE)
