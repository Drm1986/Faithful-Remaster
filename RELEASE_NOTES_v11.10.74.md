# Faithful Remaster v11.10.74 — Explicit 4K Output & Diagnostics

- Texture Manager **Recreate at 4K (force)** now bypasses the game-wide minimum original source-size rule, targeting a 4096-pixel longest edge while preserving aspect ratio.
- Game-wide 4K/Auto policies still retain their conservative per-texture source-size gate. A message explains when a texture was capped at 2K.
- 4K/2K resolution preflight logging reports source size, base RGB size, effective policy, expected target, and whether a manual override was applied.
- Result logs distinguish **learned ComfyUI 4× SR** from **Lanczos-only resizing**; image dimensions alone do not establish new material detail.
- Hash-cache route fingerprints now account for forced 4K, protecting output dimensions from cross-policy cache reuse.
- Existing outputs are retained until a fresh replacement is validated and saved.
- Both the universal backend route and the core fallback route use the new output resolution behavior.

## Recommended test
In Texture Manager, choose one material texture, select **Recreate at 4K (force)**, then inspect the **Resolution preflight** and **Output size verified** logs. For a 256×256 source, the target should be 4096×4096 if the ComfyUI base result is 1024×1024. Use 16MP Safe initially. Compare results in Dolphin XR before batch runs.

## Scope / limitations
This release makes 4K targeting explicit; it does not introduce a new diffusion model or guarantee that native 4K detail will be recovered from tiny source textures. Learned SR may fail under GPU memory pressure, in which case the fallback is labelled as Lanczos-only. Real RTX 5080 / ComfyUI rendering must still be verified on the user's installation.
