# Firmware

Official NUSA UV-K5 APRS DIGI firmware binaries.

## [REV1AB-RX2](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx2) · UV-K5 V1 DIGI only

- [NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_NORMAL_TEST.packed.bin](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_NORMAL_TEST.packed.bin) — Manual DIGI entry
- [NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_STANDALONE_TEST.packed.bin](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/download/rev1ab-rx2/NUSA_UVK5_V1_DIGI_REV1AB_RX2_WIDE1_STANDALONE_TEST.packed.bin) — Automatic DIGI startup

WIDE1-1 and WIDE2 paths are enabled together. The operator reported RX2 working on a radio. Both files retain their tested filenames. Read the [installation guide and test results](../REV1AB-RX2/README.md). [RX1](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab-rx1) and the original [REV1AB images](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ab) remain available for rollback. [REV1AG](https://github.com/stefendy-dotcom/NUSA-UVK5-APRS-DIGI-IGATE/releases/tag/rev1ag) uses a separate AGC configuration.

## Historical REV1U

- `NUSA_UVK5_APRS_DIGI_REV1U_NORMAL.packed.bin` — Normal, historical release.
- `NUSA_UVK5_APRS_DIGI_REV1U_STANDALONE.packed.bin` — Standalone, historical release.

REV1U keeps Persistence Fix1 and adds field-tested multi-device RX improvements (aggregated BK4819 RX fragments, 480-byte RX buffer, decode after about 120 ms FSK inactivity), corrected LED behavior (standby OFF, RX green, TX red), and NUSA boot branding.

## Previous

- `NUSA_UVK5_APRS_DIGI_REV1G.packed.bin` — Normal, field-tested RF baseline.
- `NUSA_UVK5_APRS_DIGI_REV1H_STANDALONE.packed.bin` — previous dedicated Standalone revision.

## Legacy Standalone

- `NUSA_UVK5_APRS_DIGI_REV1G_STANDALONE.packed.bin` — previous Standalone build retained for reference.

REV1H Standalone adds Station/Object beacon selection, editable 9-character Object Name, editable comment suffix with mandatory `NUSA DIGI` prefix, and editable APRS symbol table/code.
