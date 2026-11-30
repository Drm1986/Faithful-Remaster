> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# SeedVR2 UI contour cleanup: Mario 64 star

This is a source-silhouette cleanup block for **binary-alpha UI icons / cutout sprites**. It is distinct from preserving the outer frame of a tiling texture. It is not for soft-alpha flames, smoke or luminance glows, and it does not change the normal live tool's source-alpha contract.

## What the three supplied files showed

- Original Mario star: 32 x 32 RGBA, alpha levels 0 and 255.
- Supplied SeedVR2: 128 x 128 RGBA. Its alpha is **exactly** the original alpha resized using Lanczos (mean difference 0), not a newly inferred alpha mask. It contains 813 pixels with alpha 1–7 because of Lanczos ringing/low-opacity support.
- Supplied Strong Believer: 128 x 128 RGBA with alpha fixed at 255. This describes the supplied direct ComfyUI output; the application normally restores source alpha separately.

SeedVR2's interior, golden shading and red numeral are retained. Restoring the low-resolution source RGB along the whole contour was tried diagnostically but reintroduced coarse pixel detail, so that method was rejected and is not the delivered profile.

## Delivered block

1. Read the silhouette from original alpha. Upscale it independently using bilinear sampling rather than Lanczos.
2. Form a narrow editable rim around the silhouette; erode high-confidence opaque interior by one output pixel. The rest of the generated RGB is copied unchanged.
3. Apply a mild Gaussian RGB filter only in that rim, using SeedVR2's own colors, not the low-resolution source colors.
4. Smooth the source-defined alpha contour and restore a crisp coverage transition. This is a deliberate anti-aliasing profile; output alpha is not byte-identical to nearest-neighbor enlargement.
5. Rejoin alpha with ComfyUI's inverse-mask convention handled explicitly.

ComfyUI's native ImageBlur uses normalized kernel coordinates. Sigma values are calibrated to pixel-space radius (color about 0.7 output pixels, silhouette about 1.5). The first uncalibrated native attempt changed the silhouette too much and failed the diagnostic gate. It was not applied. The delivered graph passed with the corrected calibration; the gate threshold was not loosened.

## Actual results

Both the postprocess-only and integrated full workflows completed through the installed ComfyUI using native nodes only.

| Check | Result |
| --- | --- |
| Output dimensions | 128 x 128, same aspect and 4x scale |
| Protected generated interior RGB | Exact; maximum byte difference **0** |
| Numeral 3 review rectangle, x=40..88 / y=36..103 | Exact RGB match to supplied SeedVR2 |
| Very faint alpha pixels, alpha 1–7 | **813 -> 87** |
| Opacity mass relative to original 4x coverage | **+0.1585%** |
| Half-opacity silhouette overlap with source nearest enlargement | **98.7252% IoU** |
| Full workflow raw RGB versus supplied SeedVR2 raw RGB | Mean change **0.0** in this run |
| Original/Seed input hashes | Unchanged |
| In-game application | Not performed |

The silhouette intentionally rounds a small part of the source's pixel stair steps. Coverage and overlap metrics are diagnostics, not proof that every thin feature in every UI icon is preserved. Pixel-art assets, single-pixel strokes and other games require review. This candidate passed the contour diagnostic contract; it is not a blanket overall-quality or in-game approval.

Local evidence:

- Postprocess: `validation/local-only/ui-contour/1f3ac70f3a8346a985374bc34e886c94/`
- Integrated SeedVR2: `validation/local-only/ui-contour/0191b4307fae42ed9f02c41e94381adb/`

These folders include actual cleaned PNG, raw input, editable-rim mask, submitted prompt and report. Game images stay outside the redistributable workflow bundle.

## How to use

**Clean an existing result without regenerating SeedVR2:** load `workflows/SeedVR2_UI_ContourGuard_Post_4x_UI.json`. Choose the original dump in **Original binary-alpha UI texture** and its corresponding 4x SeedVR2 PNG in **Existing SeedVR2 output (4x)**. Run. This graph performs only contour cleanup.

**Generate and clean in one workflow:** load `workflows/SeedVR2_UI_ContourGuard_Full_4x_UI.json`. Choose the original binary-alpha UI dump and Run. Existing SeedVR2 3B INT8/VAE models are reused. The graph also saves a raw result and editable-rim mask for comparison.

The files dynamically derive target mask dimensions, but scale is **4x**. Source and generated images must have matching aspect and integer scale. The CLI validates binary alpha and mapping before execution; the graphical template requires the user to choose an appropriate binary-alpha UI asset. Do not feed glows/soft opacity into it. Generated previews go to a separate ComfyUI output prefix; no Load folder is changed automatically.

```powershell
py -3 tools/test_ui_contour.py --source 'ORIGINAL_UI.png' --seed-output 'SEEDVR2_4X.png'
# Optional: --full regenerates SeedVR2 before the same contour block.
```

**50 automated tests passed**, including protected interior/label preservation, alpha-mode exclusions, mapping checks, calibrated native sigma, full graph structure and linked dimension widgets. The exported API paths were exercised through ComfyUI; UI JSON was structurally validated. In-game RMG appearance is not yet verified.
