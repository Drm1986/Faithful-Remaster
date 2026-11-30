# Faithful Remaster v11.10.71 — Material Detail Recovery

## Changes

- New optional **Material Detail Recovery** section on the Dashboard (collapsed by default for a compact layout).
- Enhancement style modes: **Faithful**, **Balanced Detail**, **Material Rich**, **Aggressive Reconstruction**.
- Material selection: Auto, Stone, Plaster / Wall, Wood, Metal, Fabric, Ground / Sand, Skin / Hair, UI / Text, and Mixed Atlas. "Auto" does **not** perform unreliable semantic image classification.
- For bundled Clean Heart and Strong Believer ComfyUI API workflows, the enhanced styles modify the **actual SDXL KSampler** steps/denoise, ControlNet guidance, and material-specific positive/negative prompts, rather than only scaling or sharpening an image. The original bundled workflow JSON files remain unchanged.
- Small Texture Detail Boost applies restrained extra reconstruction strength on textures whose longest source side is <=256px.
- **UI / Text** and **Mixed Atlas** tags are deliberately protected: generative material changes are skipped.
- Texture Manager right-click actions: Recreate with Balanced Detail, Recreate with Material Rich, Recreate with Aggressive Reconstruction, Use game detail style, and a Set material type submenu. Applies to multiselection; per-texture metadata stored under the active game profile.
- 4K min source default on **new profiles** lowered to 128px (previously 256px); old profile preferences are preserved. Choose 128 manually on existing profiles if they still show 256.
- Additional material quality settings are included in per-texture cache fingerprints. The unchanged Faithful mode retains previous cache compatibility where other resolution settings match.
- Legacy dump protection, Create Rules, and alpha handling are unchanged.

## Suggested Prince of Persia test

1. Select **Strong Believer**, open Dashboard > Material Detail Recovery > Edit settings.
2. Choose **Material Rich** and **Stone** (or tag individual stone textures via Texture Manager), enable Small Texture Detail Boost, Save Profile.
3. Choose 4K, **4K min source = 128**, start with 3–5 stone wall textures rather than processing thousands.
4. Open Texture Manager, use Recreate with Material Rich and select Material type > Stone to tag representative textures. Compare original 11.10.70 vs 11.10.71 at identical resolution and in-game, checking tiling seams, UV edges, motifs, alpha, FPS and VRAM.
5. If details start deviating from the artwork, switch to **Balanced Detail**.

## Technical caveats

- The enhanced modes take **more GPU processing time**, and may consume more VRAM during SDXL generation; no automatic material classifier is bundled.
- Restoration cannot recover unknowable original information; new microdetail is an informed generation, not a ground-truth texture.
- 4K dimensions alone do not prove 4K worth of *detail*; optional learned SR may still be followed by Lanczos resizing under a memory budget.
- Tested locally with Python compilation, GUI launch and state collection under a virtual display, and offline ComfyUI JSON modification tests. **Not** yet benchmarked against a real ComfyUI server/RTX 5080; test selected textures first.
- Windows Python-based distribution: use run_gui.bat or the debug console launcher.
