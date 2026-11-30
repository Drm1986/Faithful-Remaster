> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Rich material previews — 2026-10-28

These are experimental ComfyUI previews, not Faithful Remaster profiles. Existing
Strong Believer, Clean Heart, Fruitful Seed, live replacement and Apply rules are
unchanged. No model weights are included.

## Try the working workflows

1. Drag `workflows/experimental_rich_material/PBRify_SR_4x_UI.json` into ComfyUI.
2. Select an **original opaque material dump** in Load Image, then Run.
3. Try the same image in `PBRify_Rich_4x_UI.json` and `PBRify_Rich_8x_UI.json`.
4. Outputs go to ComfyUI's `output/Faithful_PREVIEW_ONLY` folder. Do not point
   this test at an emulator replacement folder.

For a gentler alternative, use `PBRify_Rich_Balanced_4x_UI.json` or
`PBRify_Rich_Balanced_8x_UI.json`. These lower denoise from 0.24 to 0.16 and blend
35% refined RGB with 65% native PBRify SR at the same target dimensions. Original
opacity follows its separate branch. Blending limits the influence of synthesis;
it does not guarantee preservation of glyphs, atlas islands, seams or fine detail.
Both routes remain experimental and are not automatic replacement profiles.

TextureDAT2 and RGT Dither have separate native 4x UI workflows. Compare material
layout, small cracks, color, edge repetition and movement in VR before adopting
anything. Rich passes are inappropriate for text, HUD, particles, glows or
transparency-sensitive assets. The preview graph resizes original opacity
independently; it does not replace the application's specialized alpha workflow.

8x means **native 4x SR, Lanczos 2x, then refinement at the 8x dimensions**.
It is not a native 8x recovery model. The live test also saves a 4x-to-8x Lanczos
control so larger dimensions alone do not count as an improvement. Same seed
531012038478315 is used in Strong, Rich and SUPIR; different samplers/pipelines
do not produce identical noise merely because their seed numbers match.

## Actual checks

- Server detected all three new SR models, both SUPIR files, Xinsir Tile,
  TiledDiffusion and SUPIR nodes.
- Original Conker stone `E2E0AF25`, 64x32: Strong Believer, all three SR models,
  Rich 4x and Rich 8x generated valid images and passed the strict source-detail
  consistency floor. This floor cannot prove better visual quality.
- Original Conker water `F8F4D864`, 64x64: PBRify and RGT passed that floor;
  TextureDAT2 failed some local regions. Rich 4x/8x passed, but appearance still
  requires review. No blanket model recommendation is justified by these samples.
- Source hashes remained unchanged and restored opacity matched. Game Load
  folders were never written. Neither VR gameplay nor seamless repetition was
  validated. UI JSON links are exported from the live server schema; interactive
  import/layout has not been verified in the browser.
- **SUPIR is blocked:** the v2 wrapper loader failed CLIP conversion. The file
  loader executes, but produces black outputs on these inputs. Explicit BF16
  diffusion plus FP32 VAE did not fix the stone sample. The detail guard rejects
  it. SUPIR graphs are kept for diagnosis only, not in the ready-to-try ZIP.
  No ComfyUI package changes, new downloads or checkpoint substitutions were made.

Reports: `validation/local-only/rich-material-preview/`

- `1b3ab9d27583443cb026a76d3aae01a6`: initial water / model checks and loader errors.
- `0f3fbf22b64a4df7943ccbb46d79d8ef`: corrected Rich water 4x/8x.
- `25bf32a038b5447899f5dbdb6914c10e`: full stone comparison and Lanczos control.
- `3782419e3ceb49aea5353eff8eaadaa8`: SUPIR precision isolation; rejected.

## Repeat checks

Use a Python environment with the project's requirements:

```powershell
python -m unittest discover -s tests
python tools/test_rich_material_preview.py --source 'C:\path\original.png' --routes Strong_Believer,PBRify_SR_4x,TextureDAT2_SR_4x,RGT_Dither_SR_4x,PBRify_Rich_4x,PBRify_Rich_8x
```

Live tests require an idle local ComfyUI at port 8188. They store PNGs, execution
errors, timing, alpha checks and detail-floor results under `validation` only.
Apply is always marked unavailable in these reports. Native SR has no seed.

## Changelog

- Added three native SR previews and target-resolution Rich 4x/8x previews.
- Added diagnostic SUPIR F graph and isolated its current failure.
- Exported API/UI pairs against the installed node schema; removed external
  tagger/color-match dependencies from the downloaded example's approach.
- Added four regression checks and a read-only-source live comparison tool.
- Added Rich Balanced 4x/8x with independent opacity and a fifth graph regression
  check. The complete suite now passes 129 tests.
- Added `tools/summarize_rich_balanced.py` for equal-display-size full views and
  normalized region comparisons against native SR/Lanczos and Strong Believer.
- Excluded the known-failing SUPIR route from the default live-test selection;
  it remains available explicitly for diagnosis.
- No stable profile or default resolution changed.
