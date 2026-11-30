> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# SeedVR2 edge protection: native ComfyUI graphs

This addition preserves selected **baseline** pixels instead of assuming a generative restorer will keep texture boundaries unchanged. It uses existing ComfyUI nodes; no new custom-node installation is needed. These are standalone experiments, not an automatic Faithful Remaster replacement route.

## Three modes

| Mode | What it does | What it needs |
| --- | --- | --- |
| Border | Keeps the outer frame of current output, with a soft transition into the generated interior | Original dump and current output baseline |
| Repeat | Adds opposite-side context (including corners) before inference, crops it away at exactly 4x, then applies the border guard | A texture explicitly known to repeat periodically, plus baseline |
| Atlas | Applies the outer guard plus a supplied UV protection mask | Original, baseline and an aligned grayscale UV mask: **white = protect baseline; black = allow edits** |

Repeat mode must not be used as an automatic atlas conversion. Border mode protects only the image frame; it does not identify internal UV islands. Atlas mode cannot infer UV topology from a PNG. A white mask protects its marked pixels, not unmarked geometry or material semantics.

The default guard is **16 output pixels**, with **32 output pixels** of feathering inside it. Repeat context is **16 source pixels** on each side. Eight cropped opposite-side regions fill the context in the native graph, including every corner; it is not a gray/black outpaint border. The generated padded image is cropped back to the original extent at 4x, with no remapping or aspect change.

## Ready UI graphs for 256 x 256 original dumps

- `workflows/SeedVR2_EdgeGuard_border_256x256_UI.json`
- `workflows/SeedVR2_EdgeGuard_repeat_256x256_UI.json`
- `workflows/SeedVR2_EdgeGuard_atlas_256x256_UI.json`

Drop one into ComfyUI. In **Original dump**, choose the 256 x 256 original. In **Current output baseline**, choose the existing output with the same aspect ratio. The graph resizes that baseline to the 1024 comparison size. Atlas also needs the **UV mask: WHITE protects / BLACK edits** input. Model files are the same native SeedVR2 3B INT8 and VAE already installed.

These graphs contain explicit dimensions for **256 x 256 -> 1024 x 1024**. Do not substitute a differently sized source without regenerating the graph. The CLI below reads dimensions and prepares matching API/UI files. A higher-resolution baseline is a preview comparison only; it must not be replaced by this lower-resolution output.

The four Save Image nodes write final protected candidate, raw crop, actual baseline branch, and editable mask from the **same prompt**. The default Save prefixes are diagnostic names; the runner uses collision-safe per-run subfolders. A successful ComfyUI run does not approve replacement.

## Actual results on 28 October 2026

**42 base tests plus one quality regression = 43 tests.** They cover native wrap graph pixels/corners, crop coordinates, mask/UV requirements, guard geometry, exported links, mip diagnostics, and rejection of a blurred interior even when its edges are exact. The existing worker/UI/quality tests are retained.

Three graphs also ran through the actual local ComfyUI:

1. **Real stone, Border:** source 256, candidate 1024, baseline native 4096. Every pixel in all four 16px output edge bands matched the actual baseline branch **exactly** (maximum RGB difference 0). The raw SeedVR2 crop changed those bands, with maximum differences of 146–216. The protected result still fails image-quality diagnostics: low-frequency shift 4.303 and local detail loss 3.4641. It was not applied.
2. **Periodic synthetic surface, Repeat:** source 128, candidate 512. Wrap construction and exact cropping executed with native nodes. Average opposite-edge contrast was baseline **0.51953**, raw **2.21875**, protected **0.51953**. This demonstrates that wrap context alone did not guarantee an unchanged seam; the final guard enforced it. It does not establish realism on a game texture.
3. **Synthetic UV-stripe mask, Atlas:** source 128, candidate 512. All fully white marked internal pixels and outer guard pixels matched baseline exactly. This tests the mask mechanism, not a real game's UV topology.

All input hashes were unchanged and no game output was replaced. Local reports:

- Stone: `validation/local-only/edge-guard/51cfb53aa391454c9ce0ef627cb0d09a/report.json`
- Repeat: `validation/local-only/edge-guard/300034220a1e41dba01bac243d5e3b1e/report.json`
- Mask: `validation/local-only/edge-guard/2bb0eea9a5334b7d970b23ff9f1a360d/report.json`

Each folder includes genuine baseline/raw/protected images and `compare_3x3.html`. A repeated atlas image is only an inspection view, not a valid UV/in-game test.

## Mipmaps and limits

For the tested 16px guard, opposite-edge measurements matched the baseline through **BOX mip levels 0–4**. Differences appeared at levels 5–6 because their footprints reach into generated interior pixels. These are Pillow BOX diagnostics; the emulator/GPU may generate or filter mipmaps differently. Exact full-resolution border preservation is not an all-mipmap guarantee. A wider guard can protect a larger footprint at the cost of a smaller generated region.

The guard prevents SeedVR2 from changing the protected baseline pixels. It does not repair seams already present in the baseline, enforce matching material scale across separate dumps, guarantee authentic details, or preserve unmasked internal UV boundaries. Overall Quality Gate and visual/in-game review remain necessary. The real stone candidate remains rejected.

## Prepare or run for another texture

```powershell
# Read dimensions and export only; no inference.
py -3 tools/test_seedvr2_edges.py --source 'ORIGINAL.png' --baseline 'CURRENT.png' --mode border --prepare-only

# Actual controlled test, saving only local diagnostics.
py -3 tools/test_seedvr2_edges.py --source 'ORIGINAL.png' --baseline 'CURRENT.png' --mode repeat

# Known atlas, with a correctly aligned grayscale source-size or target-size mask.
py -3 tools/test_seedvr2_edges.py --source 'ORIGINAL.png' --baseline 'CURRENT.png' --mode atlas --uv-mask 'UV_PROTECT.png'
```

The runner rejects glows, meaningful alpha, mismatched aspect, invalid mask dimensions and busy ComfyUI queues. Repeat padding increases inference dimensions and memory demand; 4K support was not demonstrated. The supplied ready graphs were structurally validated; the API variants were the paths executed through ComfyUI.

This standalone addition is newer than the earlier 11.10.82 source ZIP. It is available separately in the workflow bundle and current workspace files.
