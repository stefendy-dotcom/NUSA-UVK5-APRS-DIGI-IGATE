# Changelog

## [REV1AB-RX2 · WIDE1-1 Fix](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx2) — 2026-12-19

- Enabled WIDE1 and WIDE2 aliases together in settings load/save, mode/path changes and Standalone entry.
- Retained RX1's decoder, 160-byte RX limit, 169-byte TX queue, duplicate suppression, path handling, RF settings and EEPROM layout.
- Each variant passed 397 recovered WIDE1 cases, 274 byte-identical WIDE2 cases, and settings/persistence tests in emulation.
- The operator reported successful hardware testing. Released the exact test binaries without further changes.
- [Test results, installation and rollback](./REV1AB-RX2/README.md).

## [REV1AB-RX1 TEST](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx1) — 2026-12-18

- Updated Normal and Standalone for REV1AB-compatible UV-K5 V1 digipeaters.
- Raised the AX.25 receive limit from 92 to 160 bytes before FCS. Added space for the closing HDLC flag and separated the 169-byte TX queue.
- Preserved frame checks, path and duplicate handling, RF registers and packed file sizes.
- Matched 2,221 Dire Wolf events in post-demodulation ARM replay, up by 455. Physical RF verification is pending. See [results and limitations](./REV1AB-RX1/README.md).

## REV1U — 2026-09-25

Field-tested firmware update for REV1U Normal and REV1U Standalone (release `rev1u`).

- Improved APRS RX compatibility with multiple transmitting devices.
- BK4819 RX fragments from one RF packet are aggregated before AX.25 decode.
- RX capture buffer increased to 480 bytes.
- Packet decode is finalized after about 120 ms of FSK inactivity.
- Field testing successfully decoded multiple APRS devices, including Yaesu FT-2DR and UV-5RH.
- First Bell-202 TX symbol is loaded before TX unmute.
- LED behavior corrected: standby OFF, RX green, TX red.
- Boot/version branding is compiled as NUSA.
- Persistence Fix1 remains included.

## Persistence Fix1 — 2026-09-23

Field-tested EEPROM persistence maintenance release for REV1G Normal and REV1H Standalone.

Fixed:

- APRS settings are now read as two 8-byte EEPROM pages instead of one 16-byte read.
- coordinates saved by Fix1 include an integrity check in unused coordinate bits while retaining legacy-read compatibility.
- REV1H Standalone Object Name / Comment persistence bug fixed: metadata is now written as five 8-byte pages instead of a single 8-byte page.
- Standalone metadata upgraded to CRC16-protected NAP3 format.
- full 9-character Object Name, full 16-character Comment, symbol table and symbol code now persist across power cycles.

Validation:

- all builds compile with `-Werror`
- packed CRC-XMODEM verified
- persistence round-trip/corruption tests passed
- power-cycle persistence tested successfully on real UV-K5 hardware


## REV1H Standalone

Standalone-only feature revision based on the proven REV1G Bell 202 / AX.25 RF engine.

Added:

- dedicated APRS-only menu
- editable standalone `APRFq`
- selectable Station / APRS Object beacon
- editable APRS Object Name, maximum 9 characters
- editable user comment suffix, maximum 16 characters
- mandatory transmitted comment prefix `NUSA DIGI`
- editable APRS symbol table (`/` or `\\`)
- editable APRS symbol code
- APRS Object alive marker `*` with pseudo timestamp `111111z`
- non-APRS HT features removed from the dedicated build to preserve flash space

Validation:

- compile verified with `-Werror`
- packed CRC-XMODEM verified
- hardware/on-air field test of REV1H pending

## REV1G

- Bell 202 AFSK TX using 1200 Hz / 2200 Hz tones.
- Hardware `TIMER_BASE0` for deterministic APRS bit pacing.
- Default TX preamble approximately 900 ms.
- Configurable `DgDly` and `DgTail`.
- WIDE2 n-N digipeater support.
- Duplicate suppression approximately 20 seconds.
- Fixed/manual position beacon.
- Position beacon TOCALL changed from `APRS` to `APZUAG` for REV1G Normal and Standalone.
- Manual `*` beacon.
- APRS weak-RX configuration.
- SoundModem RF decode confirmed in field testing.
- UV-5RH APRS digipeating confirmed in field testing.

## REV1G Standalone

Based on the proven REV1G RF engine.

Added:

- automatic APRS startup after reset/power-cycle
- forced n-N / WIDE2
- VFO A runtime lock
- RX VFO A + TX VFO A
- Dual Watch disabled
- Cross Band disabled
- `APRFq` keypad frequency menu
- dedicated APRS frequency stored in EEPROM
- simplified APRS-only configuration menu

The REV1G Bell 202 / `TIMER_BASE0` TX engine is intentionally retained.
