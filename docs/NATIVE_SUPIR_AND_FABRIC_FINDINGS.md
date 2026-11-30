> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Native SUPIR and stronger cloth trials — 2026-10-28

## Result

Built-in ComfyUI SUPIR now runs on the installed F weights without the black
images produced by the older custom wrapper. This is a functioning alternative
loader/pipeline, not a repair to that wrapper or proof of better texture quality.

Stronger cloth settings and a cloth-specific prompt did not establish a
convincing fine weave or a clear improvement over Strong. The original profiles
remain unchanged. Apply is unavailable for all these diagnostics.

## Work performed

- Compared generic cloth, cloth-specific conditioning, stronger cloth treatment
  (denoise 0.35 / influence 0.75) and cropped material context on the same source,
  selection and seed. All kept RGB outside the mask and alpha exactly equal to
  the Strong target-size baseline, and passed the source-detail consistency floor.
- Cropped context took 17.58 seconds versus 76.55 seconds for the stronger full
  atlas pass in one run. Both context and tile configuration changed; this is
  not an isolated timing benchmark or quality ranking.
- Added a native `ModelPatchLoader -> SUPIRApply` path. It uses the installed
  `SUPIR-v0F_fp16.safetensors` with the existing Dreamshaper Lightning checkpoint.
  A hard link was created at `ComfyUI/models/model_patches/SUPIR-v0F_fp16.safetensors`
  pointing to the original file in `models/checkpoints`. No weights were downloaded
  or duplicated, no old wrapper files changed, and ComfyUI was not restarted.
- Added full-frame and explicitly aligned cropped-mask variants. Crop x/y offsets
  are retained when pasting. This is not automatic material segmentation.
- Added three native-path regressions. Complete suite: **136 tests passed**.

## Native path checks

| Sample | Time | RGB outside paint | Alpha | Raw black | Detail floor |
|---|---:|---|---|---|---|
| Current character fabric, 512x1024 ROI | 15.63 s | exact | exact | no | pass |
| Original stone 128x128 -> 1024x1024 | 20.37 s | exact protected border | exact | no | **reject** |

The cloth change remains subtle. Stone has not passed the strict fine-detail
floor; the native candidate failed 175 of 257 evaluated source-grid regions.
The baseline also failed this floor in earlier checks. Do not infer improved
quality from a non-black output, a larger image, or more high-frequency energy.
No candidate has been approved as a replacement. Original hashes were unchanged,
no emulator Load folders were written, and no stable app profile was added.

## Review in ComfyUI

Local prefilled examples (depend on images/masks uploaded during these tests):

- `workflows/experimental_native_supir/Native_SUPIR_Current_Stone_8x_Diagnostic_UI.json`
- `workflows/experimental_native_supir/Native_SUPIR_Current_Cloth_ROI_Diagnostic_UI.json`

Drag one into ComfyUI and Run to review only. The stone mask protects a two-source-
pixel border. The cloth ROI coordinates belong to the current atlas, not an
arbitrary texture. Do not use that ROI blindly on another image. Paint is an
effect selection, separate from the texture's original alpha. Never paint image 1.

UI links and installed-node inputs were checked; interactive browser import was
not verified. No VR movement, UV-rendering, seamless-repeat, other checkpoint or
partially transparent source test has been performed.

## Repeat checks

```powershell
python -m unittest discover -s tests
python tools/test_strong_fabric_recipes.py
python tools/test_native_supir_material.py
python tools/test_native_supir_material.py --stone
python tools/export_native_supir_previews.py
```

Live tests require idle local ComfyUI at port 8188 and the original local samples.
They save under `validation/local-only`; exports never enable automatic Apply.

Evidence directories:

- `strong-fabric-recipes/36dd17a011224562971d06263b7bf363`: first three cloth settings.
- `strong-fabric-recipes/2f4eeaf336a9438990003142396bff91`: all four cloth settings.
- `native-supir-material/4999248b890f406cbef10fba9c0126ae`: native cloth ROI.
- `native-supir-material/fafeb3053a164263ba00f95249c60600`: native full stone.

These paths are relative to `validation/local-only/` and contain reports and PNGs.
