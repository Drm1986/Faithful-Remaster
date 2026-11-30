> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Retro Recovery: tiny and old-game texture workflow study

Follow-up: [comparison against actual Clean Heart and Strong Believer](RECOVERY_MODES_COMPARISON.md) confirms Retro is close to Strong Believer; it is not established as a major upgrade over the existing profiles. The study below compared base RGB models and SeedVR2 only.

Recommendation from the tested Conker sample: **direct UltraSharpV2 RGB super-resolution at native 4x, followed by source-opacity attachment**, without a diffusion refinement stage. The ready ComfyUI graphs are named **Retro Recovery — Faithful**. RealESRGAN is provided as an explicit **Clean** alternative, since stronger cleanup changes some source texture patterns. These are preview workflows; no new application profile was registered and no game's default mode/output was changed.

## What was actually compared

Ten real Conker originals, covering grass, a 16×16 coin, white logo, character eye, wood, masonry, water, cartoon artwork, colored UI and a flame. Thirty actual ComfyUI jobs completed: RealESRGAN_x4plus, UltraSharpV2 and native SeedVR2, each on every original. All used native 4x resolution. SeedVR2 used seed 42 and the existing native settings; the SR models do not have a random seed. To isolate RGB differences, the exact same independently resized **original alpha** was attached after every model, including SeedVR2. This therefore compares RGB model paths, not all the production profile's automatic special routes.

| Measurement, ten samples | UltraSharpV2 | RealESRGAN | SeedVR2 |
| --- | ---: | ---: | ---: |
| Completed jobs | 10 | 10 | 10 |
| Global source-detail floor passed | 10 | 10 | 9 |
| Strict source/local detail floor passed | 9 | 8 | 7 |
| Lowest source-grid visible RGB error among these models | 10 | 0 | 0 |

The last row measures absolute pixel deviation from the original after reducing each output to source dimensions. It is **not** a restored-ground-truth score: a nearest-neighbor copy can trivially match the original. The comparison supports greater source consistency in this sample, rather than proving that UltraSharpV2 is universally the best-looking model.

Visual inspection showed SeedVR2 flattening the grass and adding noisy new outlines to the cartoon image. Direct UltraSharpV2 retained the source's material/color layout more closely across this set. RealESRGAN produced a cleaner, sometimes smoother or more strongly outlined result. The coin, flame, water and logo show that model preferences still depend on the texture. Tiny logo marks should continue to use the verified white-stencil route rather than asking any RGB model to redraw characters.

Evidence and generated comparisons:

- `validation/local-only/retro-comparison/cbd8e3df2fd44cfa8a82051ce7a90646/report.json`
- `comparison.png` in that directory: all ten originals and three outputs.
- `comparison_focus.png`: grass, wood, water and cartoon artwork.

Original hashes stayed unchanged. No generated comparison was applied to the game's Load folder. There is no high-resolution ground truth or gameplay/animated-mipmap validation; passing the source floor does not certify visual improvement or seam continuity.

## Ready native ComfyUI workflows

Load a **UI** JSON into ComfyUI, select the original dump in Load Image and queue it. API JSONs are beside them.

- `Retro_Recovery_Faithful_cutout_UI.json`: UltraSharpV2, exact nearest source alpha for binary cutouts. Also suitable for opaque textures.
- `Retro_Recovery_Faithful_continuous_UI.json`: UltraSharpV2, bilinear source alpha for antialiased lettering and continuous opacity.
- `Retro_Recovery_Clean_cutout_UI.json`: same source-alpha policy, RealESRGAN RGB instead.
- `Retro_Recovery_Clean_continuous_UI.json`: RealESRGAN with bilinear original opacity.

Required models are already installed on the tested system: `4x-UltraSharpV2.safetensors` and `RealESRGAN_x4plus.safetensors` under ComfyUI's `models/upscale_models/`. No new weights were downloaded. Every graph has one learned RGB SR pass and a separate, non-learned source-alpha resize. There is no SDXL/SeedVR2 sampler, thresholded opacity, material substitution or automatic tile wrapping. Output remains 4x with unchanged aspect/placement. Do not run a cutout-alpha preset on graded opacity.

The exported native graph was also executed on actual grass and flame originals. Grass output was 128×48 with **exact source alpha**; flame output was 64×128. RGB was pixel-identical to the corresponding raw UltraSharpV2 comparison result in both cases. Continuous native tensor bilinear differed by at most **2/255 alpha levels** from the application's Pillow bilinear reference because of interpolation/rounding. It did not threshold or flatten opacity. Native verification report:

`validation/local-only/retro-native-workflows/0d9d3c0ba6864efb900da1fa238e1a95/report.json`.

These standalone graphs save previews directly in ComfyUI. They do not contain Faithful Remaster's Python Quality Gate, stencil detection, original-dump protection or reviewed Apply controls. They must not be treated as automatic approval to replace game files. The application's existing Material Lab gate and live protection rules are unchanged; registering a full Retro Recovery live profile is separate work, not something this comparison silently performed.

## Model research and limits

The [Real-ESRGAN authors](https://github.com/xinntao/Real-ESRGAN) document restoration-oriented SR and separate alpha handling. This supports the workflow family, but says nothing about which installed model wins on Conker; that recommendation comes from the local comparison above.

The author-provided catalog description for [GameAI 1.0](https://openmodeldb.info/models/4x-GameAI-1-0) explicitly excludes very-low-resolution item icons. It was not selected merely because its name mentions games. [N64clean](https://openmodeldb.info/models/1x-N64clean) is cataloged as a 1x cleanup/debanding model, not a resolution-increasing model. It was reviewed but not installed or tested here; adding cleanup before SR could remove wanted source variation and requires its own controlled test. Neither is claimed to outperform the tested routes.

## Repeat checks

```powershell
py -3 -m unittest discover -s tests -v
py -3 retro_recovery_workflow.py
py -3 tools/compare_retro_recovery.py
py -3 tools/test_retro_workflows_live.py
```

The comparison expects the supplied local Conker originals and an idle ComfyUI at localhost:8188. It writes only isolated workspace output. The native verification script currently references the recorded comparison directory above. Five new regressions cover graph routing, source alpha conventions, continuous opacity, explicit model choice and UI link validity.
