# Faithful Remaster v11.10.59

## Fixed

- Restored safe handling for Dolphin XR / Super Mario Strikers 80x80 sparse alpha mask dumps without re-enabling broad Legacy Dump Protection.
- Added a universal Create Rule for 80x80 sparse alpha / tiny mask dumps.
- Added `Sparse alpha / tiny mask` as a Custom Rule color condition.
- Preserved protection for black RGB textures with useful alpha glyph/mask detail.

## Notes

This uses Create Rules, not legacy global cleanup. The built-in universal rule can be disabled from Texture Manager > Create Rules if needed.
