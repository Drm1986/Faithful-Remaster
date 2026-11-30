# Faithful Remaster v11.10.94 — general recovery routing fixes

Corrects shared routing/composition rules rather than adding per-texture exceptions.

- Recognized white opacity-defined lettering retains the existing Separate Alpha
  result in Strong Believer/Fruitful, including final resizing, Compare and cache.
  The final composition no longer discards that mask or mistakes white RGB for opacity.
- Clean Heart now runs learned RGB recovery on nonuniform-color textures with
  continuous alpha, while preserving their original opacity independently.
  Soft alpha alone no longer turns such surfaces into resize-only effects.
- Explicit/detected glows, flat-color continuous effects, protected thin recovery
  and invalid-mask/detail safeguards retain their protection.
- Cache identities are updated so older resize-only previews regenerate.

The Windows ZIP remains standalone with Python/Tk/Pillow included. Extract the
entire folder and run Faithful Remaster.exe. ComfyUI and model weights remain separate.
Restart the app and Refresh comparison; use Recreate selected deliberately for
existing game outputs. No bulk game-file replacements occur during this upgrade.

Verification includes synthetic textures with unrelated names, multiple sizes and
both straight/premultiplied white encodings, plus the reported Nintendo/logo and
butterfly originals. Real Compare and Worker runs passed at 4x/8x with identical
cache replay, and original dump/game hashes were unchanged. See
docs/GENERAL_RECOVERY_ROUTING.md for exact scope and constraints.
