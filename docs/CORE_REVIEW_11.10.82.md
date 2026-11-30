> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Core review and validation: 11.10.82-dev

## What was reviewed

The active live Worker installed by `faithful_universal.py`, original core processing helpers, workflow/profile selection, output sizing, RGB/alpha processing, cache restoration, atomic saving, Material Lab, configuration persistence and the active dashboard/settings were traced together. The main file remains a large legacy GUI module, with an adapter that replaces the Worker method. This release extracts pixel contracts into `texture_core.py` and material graph construction into `material_workflows.py`; it does not claim a complete rewrite of every emulator integration.

| Finding | Change |
| --- | --- |
| RGB diffusion treats a light map as a physical surface | Narrow smooth-radial luminance detector and explicit **Effect / Glow** material tag; effects bypass AI and preserve stored channels |
| UltraSharp alpha SR can change soft opacity | Remove learned alpha from active production/comparison; reconstruct original alpha at final size |
| Repeated alpha resizing/optional RGB SR | Final source-based opacity validation before commit; soft opacity uses bilinear, binary cutout uses nearest |
| Material Rich globally tunes the same recovery graph | Live recovery ignores legacy material-style overrides; separate reviewed material graph with independent structure/appearance inputs |
| Extra Auto sizing can add another SR pass without a deliberate request | **Workflow native (4x)** default; legacy Auto/Keep-current migrate to native; 2K/4K remain explicit |
| Input uploads on one thread can reuse the same filename | UUID per upload, so original guide and appearance cannot overwrite one another |
| Cache could be copied before it was validated, then delete existing output on error | Validate candidate dimensions/opacity first; failed cache/inference preserves previous output |
| Dump can change during inference | Source hash checked before commit |
| Processing-layer failure silently falls back to legacy implementation | Fail startup instead of processing without safeguards |

## The supplied candle file: measured diagnosis

`tex1_64x64_1c6fda5c9f8b9c9c_14.png` was read from the supplied Dolphin **Dump/Load/Textures/GPTE41** paths.

- Dump: 64 x 64 RGBA; alpha **255..255**.
- Existing output: 256 x 256 RGBA; alpha **255..255**.
- Alpha difference: **0**. The observed problem is in RGB: a smooth neutral light had become a textured solid-looking disk. The exact game blend state is not available from the PNG, so no additive/premultiplied assumption is applied.
- The actual production Worker produced an isolated 256 x 256 recovery candidate with **zero inference jobs**. Source RGB is resized conservatively, with alpha left opaque as the game stored it. Black is not converted into transparency.
- RGB mean absolute error against that source-preserving resize: old **9.4522**, new **0.0**. This measures fidelity to the chosen resize, not an independent aesthetic score.
- Original Dump and installed Load hashes were unchanged. No emulator output was replaced. An in-game candle test is still required.

Candidate and full local evidence:

`validation/local-only/candle/live-output/tex1_64x64_1c6fda5c9f8b9c9c_14.png`

`validation/local-only/candle/production-regression.json`

## Two pathways

**Upscale / Recover:** Clean Heart and Strong Believer API/UI files are unchanged. Ordinary opaque textures keep their selected recovery workflow. Binary cutouts use learned RGB SR without diffusion. Continuous-alpha effects, the narrow luminance-glow class and explicitly tagged effects use source-preserving recovery. Small effects are not discarded by the generic tiny-texture filter.

**Material / Realistic:** select an opaque material in Texture Manager and open Material Lab. This path remains a review workflow, not automatic live replacement. Node 1 supplies appearance; node 13 supplies an independently uploaded upscaled original dump as the structural guide. Tile ControlNet no longer receives reference-conditioned appearance as its geometry. VAE encoding/decoding use tiling. Lightning and full SDXL use separate sampling configurations. Tiled VAE reduces VAE memory; it is not a tiled 4K diffusion implementation. The existing 1024px material cap and no-downgrade gate remain.

Exported files in `workflows/`:

- `Material_Realistic_Lightning_API.json` and `_UI.json`: existing installed Lightning checkpoint, DPM++ SDE/Karras, low CFG.
- `Material_Realistic_SDXL_Quality_API.json` and `_UI.json`: optional `sd_xl_base_1.0.safetensors`, full-model sampling. Missing weights cause an explicit error; there is no silent fallback.

The editable UI graphs expose both image inputs. In standalone ComfyUI use, appearance and original guide must already have matching dimensions/aspect. The app prepares both automatically. Material prompts and seed are visible in the graph.

## Actual material test: no proven improvement

The new dual-input Lightning graph ran twice through local ComfyUI, on the same stone dump/current output/reference as the earlier test, Balanced controls, seed 42, 1024 comparison resolution:

| Route | Fine-detail change | Worst local loss | Decision |
| --- | ---: | ---: | --- |
| Restore | -0.733 | 1.5400 | Keep baseline |
| Enhance | -0.477 | 0.9998 | Keep baseline |

Report: `validation/local-only/comparisons/9fd702e1d2cf455c9d1209b38cc7033b/comparison.json`.

Neither result beats the baseline under the existing conservative gate. No candidate was applied. The old score also conflates noise and useful high frequencies, so it can reject genuine denoising; it cannot prove realism. It remains conservative until there is stronger evidence. This release improves separation, diagnosis and protection; it does not claim that another Lightning sampling configuration solved material quality.

## Model recommendations and their status

1. **RealESRGAN_x4plus**, already present locally: compare against UltraSharp on several actual dumps, holding scale constant. It is a practical restoration candidate, not a promise of superior game textures. The [author's project](https://github.com/xinntao/Real-ESRGAN) provides tiled inference and image/alpha handling; this app still preserves game alpha independently.
2. **SDXL Base 1.0 + the existing Tile ControlNet**: the separate quality graph is ready, but its checkpoint is **not installed and was not tested**. The [official model card](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) documents standalone base use and img2img stages. It is a quality experiment, not a guaranteed improvement or a live-speed recommendation.
3. **SeedVR2 3B FP8**: preferred next controlled restoration benchmark before spending effort on stronger material hallucination. The [official integration](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) describes FP8 with block swapping/VAE tiling for 12–16GB cards. Integration/weights, actual RTX 5080 latency, memory and game-texture fidelity remain **untested** here. No nodes, packages or models were installed into the working ComfyUI.

The installed DreamShaper model is a Lightning model. Its [author's example](https://huggingface.co/Lykon/dreamshaper-xl-lightning) uses few-step generation with low guidance. Applying generic full-model sampling assumptions to it is not a sound quality plan; this is why the two material profiles are explicit.

## Settings cleanup and rollback

Removed from the active interface: global detail-style/boost controls, Structure Lock, Edge Guide, generated alpha API/node/inversion controls, the alpha-preservation off switch, and direct aggressive material recreation. Per-texture material tagging, useful output size/memory controls, backend settings and game-specific exclusion rules remain.

Retired fields are neutralized in runtime configuration and omitted from saved config/profile records. Internal legacy readers remain for compatibility with the large existing module. No per-user settings were edited during development. On first write by this build, existing `config.json` and `profiles.json` are copied to `Faithful Remaster/migration_backups/11.10.82-dev/` before cleanup; backups are not overwritten. The installed application copy remains available, and those JSON backups support rollback.

## Verification and how to try it

- **35 automated tests passed**, including the real Worker, mode comparison, opacity/pixel contracts, RGB glow protection, exclusion of grayscale materials/hard disks, cache/backend failure, stale input, upload uniqueness, config backups, Lab gates and real Tk window lifecycle.
- Syntax compilation passed for project Python modules and test/tool files.
- Full **V11App** opened/closed successfully with isolated settings; actual settings collection passed and retired controls were absent.
- The actual candle file was processed into an isolated output folder, with installed inputs/outputs unchanged.
- The new Lightning material API graph completed through the local ComfyUI. The SDXL quality graph and graphical import of exported UI graphs were not runtime tested.
- Existing CH/SB workflow files were checked against the supplied v11.10.80 package. No blanket game-compatibility or live-frame-rate claim is made.

Run `Run Faithful Remaster.cmd` from this folder. The launcher uses the available bundled Python on this machine, or `py -3` elsewhere; Pillow is required. Keep normal live processing on Clean Heart/Strong Believer. For an unrecognized effect, tag it **Effect / Glow**, then recreate only that selected texture after reviewing it. The repaired candle candidate above is available separately; development did not install it into Load.

Regression command:

```powershell
py -3 -m unittest discover -s tests -v
```

The source ZIP excludes diagnostics, settings, model weights, game textures, saves, caches and bytecode. Local validation artifacts are intentionally not redistributable package content.
