> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Plain SeedVR2 + existing Separate Alpha workflow

This experiment follows the requested old arrangement: SeedVR2 produces appearance without contour/edge cleanup; the original texture separately enters the existing Alpha API; its processed opacity is attached to the unchanged SeedVR2 RGB.

No contour band, blur, levels, source-mask fallback, reference material transfer or edge blending is added. The Alpha workflow is `Faithful_Alpha_Workflow_API.json`, using **4x-UltraSharpV2.safetensors**, with no extra inversion setting. Its original nodes/parameters are cloned unchanged; identifiers are remapped solely to avoid collisions. The final inverse-mask adapter accounts for ComfyUI's Join Image With Alpha convention.

## Ready workflows

- `workflows/SeedVR2_SeparateAlpha_Full_UI.json`: choose the original dump once; run SeedVR2 and the separate Alpha branch, then join their results.
- `workflows/SeedVR2_SeparateAlpha_Post_UI.json`: choose the original dump and an existing corresponding 4x SeedVR2 result. Only the Alpha branch runs; SeedVR2 RGB is not regenerated.

API versions are provided beside each UI graph. Both paths save the final candidate, unchanged RGB evidence and processed grayscale alpha separately. The legacy Alpha model is a 4x upscaler, so RGB and Alpha must both be 4x the same original with the same mapping/aspect.

## Actual full-workflow Mario test

Original: `SUPER MARIO 64#C99B5909#0#2_all.png`, 32 x 32. Output: 128 x 128. SeedVR2 3B INT8, seed 42, one step, CFG 1, Euler / Simple, native template settings.

| Check | Result |
| --- | --- |
| Final RGB versus raw SeedVR2 | **Exact; maximum change 0** |
| Regenerated SeedVR2 RGB versus supplied SeedVR2 PNG | **Mean change 0.0** |
| Final alpha versus actual processed Alpha workflow image | **Exact; maximum change 0** |
| Alpha fallback to original | **None** |
| Faint-alpha pixels, alpha 1–7 | **813 -> 125** |
| Half-opacity silhouette IoU versus source nearest enlargement | **96.3904%** |
| Inputs and legacy Alpha JSON | Unchanged |
| Game replacement | Not performed |

Report and genuine images:

`validation/local-only/seedvr2-separate-alpha/c93573dcd91c404caf8646a570544276/`

The Alpha workflow changed the silhouette more than source enlargement. This is a real legacy-model result, not a guaranteed shape improvement. Curled details already present inside opaque RGB, such as the white highlight, remain in the RGB because the requested path deliberately does not edit it. The result is for visual/in-game comparison, not automatic quality approval.

**54 automated tests passed**, including four new checks proving exact legacy graph reuse, correct final RGB/alpha routing, absence of contour additions, and the post-only path's lack of a SeedVR2 sampler. The full and post-only API paths both executed on local ComfyUI and produced pixel-identical final RGBA. Post-only was deferred while the queue was busy, then completed when idle. Its report is in `validation/local-only/seedvr2-separate-alpha/eecc371526c745b39b4f9dfc4e571192/`.

## Run the controlled test

```powershell
py -3 tools/test_seedvr2_separate_alpha.py --source 'ORIGINAL.png' --seed-output 'SEEDVR2_4X.png'
# Add --post-only to reuse existing SeedVR2 RGB instead of regenerating it.
```

The initial experiment was standalone. Build **11.10.83-dev** integrates this arrangement as the explicitly selected third profile **Fruitful Seed**, including processed-alpha final save and cache support. Other profiles retain the source-alpha contract. See [integrated profile instructions and tests](FRUITFUL_SEED.md). Game textures were not replaced during development.
