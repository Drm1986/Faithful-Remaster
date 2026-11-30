> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Strong tone-only merge preview — 2026-10-28

## Try it

Load `workflows/experimental_strong_tone/Strong_Tone_Only_Preview_UI.json` in
ComfyUI, select an **original opaque texture**, and Run. Output is saved under
`output/Faithful_PREVIEW_ONLY/Strong_tone_only`. No new weights or custom nodes
are needed beyond the existing Strong setup. Scale remains native 4x.

The local stone demo has the verified original ComfyUI input preselected:
`Strong_Tone_Only_Current_Stone_UI.json`. It depends on that local input file.

This is not a stable app profile or an automatic replacement workflow. Keep
transparent sprites, glows and UI on the existing recovery/alpha routes.

## Change

The current Strong merge mixes detail from UltraSharp and a RealESRGAN cleanup
donor. The experimental merge instead uses the donor only for bounded changes
to low-frequency tone. It retains native UltraSharp detail, not residual noise
copied back from the original low-resolution grid.

A 9x9 triangular filter estimates donor/native low-frequency appearance. Donor
tone difference is limited to 6/255 per channel before the existing cleanup
influence. This limit applies to the donor correction stage, not the entire
final output versus the baseline. The previous merge supplies a four-pixel
band in the new merge node. The unchanged final SDXL refinement stage still
runs; only the outermost final pixel band is confirmed exactly identical to
baseline in these tests. No tile-repeat or mip/VR validation was performed.

Models, checkpoint, sampler, seed, prompts, target dimensions and final detail
shader are unchanged. No source-grid projection is applied. No existing
workflow JSON or live configuration was modified.

## Actual comparison

Six live jobs: tone-only and a no-donor control on each of the same three originals.
Recorded Strong baselines come from native comparison run
`dcf3c5ada997419aa1c43fd6f19d2b74`; original hashes were checked.

| Source | Current Strong source-grid error | Tone-only error | Strict local floor |
|---|---:|---:|---|
| GPTE41 stone, 128x128 | 6.50067 | 5.51436 | reject |
| GPTE41 character atlas, 256x256 | 2.29351 | 2.06329 | pass |
| Conker stone, 64x32 | 3.28597 | 2.99398 | pass |

These errors measure source consistency, not visual quality. Stone's original-
grid contrast ratio improved from 0.5848 to 0.6545, but some local regions still
fail the fine-detail floor. Passing it remains insufficient to prove improvement.

Visual review shows more native stone texture and less donor smoothing, without
the harsh source-noise reinsertion from the projection trial. Atlas differences
are modest. All three tone-only results preserved the baseline's outermost RGB
pixel band exactly and restored alpha exactly; source hashes were unchanged.
The no-donor control lowered source error further but changed the border, so it
is retained as an analysis control rather than the ready-to-try workflow.

No candidate was approved or copied to emulator Load folders. Apply stays
unavailable in these diagnostic reports. No high-resolution ground truth,
VR motion, other game batch or partially transparent source test exists.
Interactive browser import of the new UI file has not been checked. API
execution and exported shader/dynamic links were validated.

## Changelog and repeat checks

- Added a copy-only Strong graph builder and bounded tone donor shader.
- Added graph/routing regressions ensuring the stable workflow, sampling and
  final refinement shader remain unchanged. Complete suite: **141 tests passed**.
- Exported an experimental API/UI pair without altering any default profile.

```powershell
python -m unittest discover -s tests
python tools/test_strong_frequency_merge.py
```

The live test needs idle ComfyUI and the recorded baseline run above; rerun the
native comparison if changing baseline weights/workflows, then explicitly update
the test's reference path. Diagnostic images and full report:
`validation/local-only/strong-frequency-merge/a5072221e6aa41a6bb2d4230922d723d/`.
