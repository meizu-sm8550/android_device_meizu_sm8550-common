# Meizu SM8550 Common

This directory hosts shared product and board definitions for Meizu SM8550 devices.

- `common.mk`: shared product-side configuration.
- `BoardConfigCommon.mk`: shared board/platform configuration.

Per-device trees (for example `device/meizu/m2391`) inherit these files and keep
only model-specific deltas.
