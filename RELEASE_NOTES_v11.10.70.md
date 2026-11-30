# Faithful Remaster v11.10.70

## Target Output Resolution and Optional AI Detail Pass

- Added output-resolution policies per game/profile: **Auto**, **Keep current (4x)**, **2K** and **4K** in Dashboard.
- Added **4K minimum source short side** (128 / 256 / 512), **Skip AI below** (16 / 32 / 64), and selectable AI SR memory budget (**16MP Safe** / **36MP High Detail**, opt-in) settings.
- Added Texture Manager actions: **Recreate at 2K**, **Recreate at 4K**, and **Use game resolution**. Per-texture overrides survive restarts, saved in each profile.
- After existing Clean Heart / Strong Believer SDXL generation, Faithful Remaster may run a **learned Super Resolution pass** using that preset's existing ComfyUI upscale model. The second pass runs only if the target resolution requires it and the predicted 4x intermediate stays under a safety pixel budget (default 16 megapixels).
- **Important quality caveat:** On very large inputs, or if the secondary upscaler fails/is unavailable, FR uses Lanczos interpolation to reach the target. This produces a larger file, **not additional learned detail**, and logs the fallback explicitly. Input images with insufficient source detail cannot be guaranteed true 4K detail.
- Exact aspect ratio is retained and processed alpha is resized separately to preserve transparency and atlas geometry.
- Improved output saving so non-PNG emulator replacements are converted to the correct file format instead of writing PNG bytes under other extensions.
- The primary ComfyUI RGB output is removed from ComfyUI storage only **after** a successful final save, if automatic output cleanup is enabled.
- Resolution mode and relevant limits are included in the hash-cache signature to prevent stale 4x caches being used for higher-resolution outputs.
- This is a **Python Windows distribution**. Launch with `run_gui.bat` (Python + Pillow required); it does not contain a newly compiled EXE.

## Suggested testing

1. Save profile with target **Auto**. Restart FR and verify value stays selected.
2. Right-click one existing large texture → **Recreate selected at 4K**. Confirm its output long edge and transparent edge behavior.
3. Compare 2K and 4K outputs in the emulator, not only in the preview; verify VRAM usage, seams and alpha masking.
4. Do not process thousands of textures with global 4K until disk/VRAM/performance have been checked.
