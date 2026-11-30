> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Strong Material Masked — experimental preview, 2026-10-28

## Try it

For the current local character sample, load
`workflows/experimental_strong_material/Strong_Material_Current_Fabric_Demo_UI.json`
in ComfyUI and Run. The original and a fabric-only test mask are already selected.
This local demo depends on the test images still existing in ComfyUI's input folder;
it is not included in the portable workflow ZIP.

For another **opaque** material/atlas:

1. Load `Strong_Material_Masked_8x_UI.json` (or the 4x variant).
2. Select the **same original dump** in both image nodes.
3. Right-click the second image node, open MaskEditor and paint only the material
   you want enriched. Leave faces, text, ornaments and atlas boundaries unpainted.
   Use soft brush edges where a material surface continues across the selection.
4. Save the mask and Run. Compare the baseline preview and final output at the
   same display size. Saved PNGs stay under `output/Faithful_PREVIEW_ONLY`.

Selection is manual, not automatic material recognition. Keep sprites, glows and
transparency-sensitive assets on their existing recovery/alpha workflows.
An empty mask leaves the result unchanged, though the generation branch still
computes. Source image and painted image must have matching dimensions.

## What changed

- Replaced the PBRify base with the current Strong Believer graph.
- 8x baseline is Strong 4x followed by Lanczos 2x; it is not native 8x restoration.
- A separate SDXL Tile/Tiled Diffusion pass adds appearance only inside paint.
  Denoise 0.20, generated RGB influence 50%, seed 531012038478315.
- Strong's RGBA output is explicitly split to RGB before the Tile ControlNet.
  Original source opacity follows its own branch after compositing.
- Final masked composite retains the untouched target-size Strong baseline
  wherever the mask is zero. This preserves that baseline, not unknown lost
  original detail or high-resolution ground truth.
- Fixed experimental UI export to preserve dynamic GLSL shader socket links.
- No stable application profile, live replacement behavior or Apply rule changed.

## Actual validation

Source: original GPTE41 `tex1_256x256_085073839a99b0d1_14.png`, 256x256.
Output: 2048x2048. Two actual ComfyUI jobs after fixing the RGBA/RGB mismatch:

| Case | Measured result |
|---|---|
| Empty mask | Entire RGB exactly equal to baseline; alpha equal |
| Fabric-only mask | Every RGB pixel outside selection exactly equal; alpha equal |
| Selected fabric | Nonzero change, mean absolute RGB difference 1.127623 / 255 |
| Both cases | Passed strict source-detail floor; original SHA256 unchanged |

Visual gain inside the fabric selection is slight. This proves selective
protection on the tested sample, not superior material quality. No automatic
replacement was approved or applied. No VR movement, seams, mesh UV rendering,
soft-mask or partially transparent source test was performed. Only 8x ran live;
4x was exported and schema/unit checked. Browser UI import/MaskEditor interaction
has not been tested; the live test supplied the equivalent painted RGBA input
through the API.

First generation took 93.59 seconds. Changing only the mask took 1.29 seconds
because ComfyUI reused the computed appearance branch. These single-run timings
are not a general live performance benchmark.

The complete automated suite passes **133 tests**. Added regressions cover
Strong-only base selection, RGB-only conditioning, independent opacity/mask,
stable workflow immutability and dynamic shader UI links. Both graphs have
complete installed-node inputs and API/UI link counts (62 at 4x, 63 at 8x).

Repeat checks with project dependencies and idle ComfyUI on port 8188:

```powershell
python -m unittest discover -s tests
python tools/test_strong_material_masked.py
```

The live test uses the local GPTE41 sample above. It writes diagnostic PNGs and
the report only; it does not write emulator replacement folders.

Report and comparison:
`validation/local-only/strong-material-masked/4e85f7467d1b4bcda1c17e0cf58b5e02/`
