# NUSA UV-K5 APRS Digipeater — Bahasa Indonesia

## [REV1AB-RX2 · Perbaikan WIDE1-1](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx2) — 19 Desember 2026

[NORMAL](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_NORMAL_TEST.packed.bin) · [STANDALONE](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_STANDALONE_TEST.packed.bin) · [ZIP](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1.zip) · [SHA-256](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/SHA256SUMS.txt)

Pilih **Normal** untuk HT biasa atau **Standalone** agar DIGI otomatis aktif. Khusus UV-K5 V1 DIGI yang sesuai dengan REV1AB-RX1. V3 dan iGATE menggunakan firmware lain.

RX2 memperbaiki WIDE1-1 agar aktif bersama WIDE2-1 dan WIDE2-2, termasuk saat konfigurasi dimuat ulang dan Standalone mulai bekerja. Batas RX AX.25 tetap 160 byte sebelum FCS. Pengguna melaporkan pengujian radio berhasil. Baca [penjelasan, cara memasang, hasil uji dan panduan pemulihan](./REV1AB-RX2/README.md).

- [Rollback RX1, riwayat pengujian dekoder dan batas hasil uji](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx1)

> Uraian WIDE2-only di bagian riwayat berlaku untuk firmware terdahulu. RX2 mendukung WIDE1-1 dan WIDE2 bersamaan.

---

## REV1AB asli untuk pemulihan

Perbaikan **PATH FULL** sudah dibuktikan di RF nyata menggunakan build diagnostic REV1Z sebelum teks diagnostic dibuang.

Firmware:

```text
firmware/NUSA_UVK5_APRS_DIGI_REV1AB_NORMAL.packed.bin
firmware/NUSA_UVK5_APRS_DIGI_REV1AB_STANDALONE.packed.bin
```

Release: [rev1ab](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab)

### Perbaikan utama

- buffer retransmit/path menjadi **160 byte**;
- WIDE2-N tetap menghasilkan trace normal `MYCALL*,WIDE2-(N-1)` bila slot address tersedia;
- bila seluruh slot address AX.25 sudah terpakai, alias WIDE2 diturunkan langsung sehingga packet valid tidak lagi dibuang;
- engine RX/decode kompatibilitas terbaru tetap dipertahankan;
- LED tetap standby mati / RX hijau / TX merah;
- Persistence Fix1 dan branding NUSA tetap dipertahankan;
- seluruh teks diagnostic `D:...` sudah dihapus dari build produksi.

Packet yang sebelumnya berhenti pada `D:PATH FULL` berhasil mencapai `D:TX OK` dan terbukti dipancarkan ulang lewat RF pada pengujian REV1Z.

SHA256 Normal: `0b0611bb6bdbd5f07f12e5b51c4ad438b190e526edc790e717ecef97a9196afe`

SHA256 Standalone: `7cec5d4422556113032eb34e1f86d338b0b0a5ccb6e31bf53ef74ebfa887879a`

## Riwayat Standalone REV1H

**REV1G Normal tetap menjadi baseline RF yang sudah field-tested. REV1H hanya merevisi versi Standalone.**

Firmware:

```text
firmware/NUSA_UVK5_APRS_DIGI_REV1H_STANDALONE.packed.bin
```

Release: [rev1h-standalone](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1h-standalone-fix1)

Menu APRS Standalone REV1H:

```text
TxPwr
APRFq
DgCall
DgSSID
DgDly
DgTail
PosBcn
BType
ObjNam
BComnt
SymTbl
Symbol
BLat
LatNS
BLon
LonEW
```

Fitur baru:

- `BType`: pilih beacon Station atau APRS Object.
- `ObjNam`: Object Name dapat diedit, maksimum 9 karakter; default `NUSA-DIGI`.
- `BComnt`: suffix comment dapat diedit, maksimum 16 karakter.
- `SymTbl`: pilih symbol table utama `/` atau alternate `\`.
- `Symbol`: kode symbol APRS dapat diedit.
- Beacon Object memakai alive marker `*` dan pseudo timestamp `111111z`.
- Comment yang dipancarkan **selalu diawali `NUSA DIGI`**. User hanya mengedit teks setelah prefix tersebut.

Contoh jika `BComnt = WAMENA`:

```text
NUSA DIGI WAMENA
```

Status REV1H Standalone: **build verified + packed CRC verified**, tetapi **belum field-tested pada hardware/on-air**.

SHA256:

```text
d567603ced9ef646109e2049218ab65d71028ec7572b09f33d12ca27e87e47b2
```

---

Firmware APRS digipeater untuk **Quansheng UV-K5**.

REV1U tersedia dalam dua varian berikut.

1. **REV1U Normal**
2. **REV1U Standalone Digipeater**

## REV1G Normal

Gunakan versi ini jika UV-K5 masih ingin dipakai lebih fleksibel dan APRS diaktifkan secara manual.

Firmware:

```text
NUSA_UVK5_APRS_DIGI_REV1G.packed.bin
```

Fitur penting:

- Bell 202 1200/2200 Hz
- APRS 1200 baud
- AX.25 / HDLC
- WIDE2 n-N digipeater
- duplicate suppression sekitar 20 detik
- beacon posisi otomatis dan manual
- `DgDly` dan `DgTail`
- TX hardware timer `TIMER_BASE0`
- sudah berhasil didecode SoundModem pada pengujian RF nyata
- sudah berhasil mendigi packet APRS dari UV-5RH

Konfigurasi dasar:

```text
DgPeat = n-N
DgCall = CALLSIGN tanpa SSID
DgSSID = SSID
DgDly  = 900 ms
DgTail = 60 ms
```

Untuk masuk APRS gunakan Long F2 jika action F2 Long sudah diatur ke APRS.

## REV1H Standalone

Gunakan versi ini jika UV-K5 akan dijadikan **APRS digipeater permanen**.

Firmware:

```text
NUSA_UVK5_APRS_DIGI_REV1H_STANDALONE.packed.bin
```

Setelah radio dinyalakan:

```text
POWER ON
   ↓
VFO A aktif
   ↓
Dual Watch OFF
Cross Band OFF
   ↓
n-N + WIDE2
   ↓
APRS aktif otomatis
```

Tidak perlu Long F2.

### Menu standalone

```text
TxPwr
APRFq
DgCall
DgSSID
DgDly
DgTail
PosBcn
BLat
LatNS
BLon
LonEW
```

`DgPeat` tidak ditampilkan karena standalone selalu menggunakan:

```text
n-N + WIDE2
```

### Mengatur frekuensi

Buka:

```text
MENU → APRFq
```

Masukkan 8 digit:

```text
14439000 = 144.39000 MHz
14480000 = 144.80000 MHz
14464000 = 144.64000 MHz
```

Tekan `MENU` untuk menyimpan.

Saat mengetik:

```text
EXIT = backspace
```

Frekuensi disimpan di EEPROM dan dipakai kembali setelah radio mati/hidup.

### VFO Standalone

```text
TX VFO = A
RX VFO = A
Dual Watch = OFF
Cross Band = OFF
```

VFO B tetap ada dalam struktur internal firmware, tetapi tidak dipilih saat APRS bekerja.

## Beacon Posisi

TOCALL beacon posisi pada REV1G Normal dan Standalone:

```text
APZUAG
```


Beacon otomatis:

```text
PosBcn = ON
```

Interval sekitar 10 menit.

Beacon manual:

```text
*
```

Beacon manual tetap dapat dikirim walaupun:

```text
PosBcn = OFF
```

Contoh posisi:

```text
2.5515 S
140.7102 E
```

diisi:

```text
BLat  = 25515
LatNS = S
BLon  = 1407102
LonEW = E
```

## Contoh Digipeat

Packet masuk:

```text
YF9UAG-7>APZUAG,WIDE2-2:...
```

setelah didigi oleh `YF9UAG-3`:

```text
YF9UAG-7>APZUAG,YF9UAG-3*,WIDE2-1:...
```

## Catatan Flashing

Gunakan file:

```text
*.packed.bin
```

Jangan flash `.raw.bin` kecuali benar-benar memahami penggunaannya.

REV1G adalah baseline RF yang sudah terbukti pada pengujian nyata. Pada standalone, engine Bell 202 / AX.25 / TIMER_BASE0 REV1G dipertahankan; perubahan utamanya ada pada autostart, menu frekuensi, penyimpanan EEPROM, dan penggunaan VFO A saja.

Operator tetap bertanggung jawab menggunakan frekuensi, callsign, power, dan operasi unattended sesuai peraturan radio amatir yang berlaku.
