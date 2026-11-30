# Faithful Remaster v11.10.53

This update expands Texture Manager > Create Rules with a Custom Rule section.

## Added

- Custom Rule controls inside Create Rules.
- Scope selector: Game specific or Universal.
- Action selector: Warn only, Included / protect, Exclusion only, Exclusion + quarantine.
- Resolution matching, for example `640x368` or `1024x512`.
- Color matching: Empty / transparent, Totally black, Totally white.

## Safety

- No permanent delete.
- Quarantine remains reversible.
- Universal black/white rules protect useful non-empty alpha glyphs, masks and overlays.
- Included / protect rules are checked before quarantine/exclusion rules.

## Watch behavior

Approved enabled Create Rules are applied on startup, during watch, and again before ComfyUI processing.
