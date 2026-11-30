# Fruitful Seed zero-noise integration (11.10.90-dev)

Updated per user request: Fruitful cutouts now use the **existing Separate Alpha**
workflow, with its nodes and 4x-UltraSharpV2 settings unchanged. The resulting mask
is attached to the RGB result and retained through 6x/8x/2K/4K final sizing.
Flat, inverted or unrelated masks fail validation before replacing an existing file.
Continuous-opacity effects/glows, protected lettering and thin recovery keep their
existing source-alpha safeguards. Opaque RGB jobs skip the alpha model.

Actual separate-alpha validation: a private 32x64 cutout produced 128x256 at 4x
and 256x512 at 8x. Both processed masks differed from simple original-mask resizing,
survived save and Compare, and had byte-identical cache replays. Evidence:
`validation/local-only/seedvr2-integration/separate-alpha/report.json` and `worker.log`.
Run `python tools/validate_seedvr2_separate_alpha.py` against the local backend to
repeat without writing installed game textures.

Launch the project using `Run Faithful Remaster.cmd` or the desktop shortcut.
Choose Fruitful Seed in Dashboard/Profiles, then the desired Output Resolution.
The existing Custom routing main/fallback choices also use the new Fruitful route.
Texture Manager Compare modes continues to bypass size diversion, so its Fruitful
column really runs Fruitful rather than the selected small-texture fallback.
Use Refresh comparison to regenerate a preview; use Recreate selected deliberately
for an existing game replacement. Existing outputs are not automatically overwritten.

The original dump determines the native 4x size: 32x32 -> 128x128, 64x64 -> 256x256.
6x/8x are exact source multiples. 2K/4K target the long edge while preserving aspect.
The existing global 4K source-size gate still applies; an explicit Texture Manager
Recreate at 4K bypasses it. The validation run lowered the minimum source edge to
32 in isolated test settings to exercise the full 4096-pixel output path.

Inference uses official ComfyUI-SeedVR2_VideoUpscaler v2.5.24 and its 3B FP8 model,
seed 42, both extra noise scales zero, no color correction, tiled VAE 512/128,
CPU offload and 24-block swap. Built-in native SeedVR2 INT8 is no longer the bundled
Fruitful RGB route. Cutout alpha uses the Separate Alpha branch; protected continuous
opacity is restored independently after final sizing. Protected lettering/effects and
the original-detail guard retain their existing specialized routes.

The custom nodes and dependencies are installed in the local portable ComfyUI.
New weights are in `ComfyUI/models/SEEDVR2/`:
`seedvr2_ema_3b_fp8_e4m3fn.safetensors` and `ema_vae_fp16.safetensors`.
The normal backend at http://127.0.0.1:8188 was started and verified to expose
SeedVR2VideoUpscaler. Another installation needs the same nodes/dependencies and
weights, followed by a ComfyUI restart; a missing node/model is an error and will
not silently substitute the old path. Production app backend/settings were not changed.

API content hashes change the Fruitful cache identity. Old cached generated images
cannot masquerade as this route. The application also migrates the bundled profile
to the Separate Alpha policy and enables its existing final-resolution stage, preserving genuinely
custom workflow paths. Legacy custom SeedVR2 node-11 graphs remain supported.

## Verification

Run `python -m unittest discover -s tests -p 'test_*.py'` (186 passed).
Includes real Tk profile selection, routing/comparison isolation, 6x/8x/2K/4K worker
contracts, original alpha, white stencils, protected effects, SR failures, caches,
and Lab Quality Gate regression checks.

Run `python tools/validate_seedvr2_integration.py` against the idle test backend
on port 8191. It uses private dump/load/settings directories, never installed game
output paths. Actual results:

| Source | Policy | Actual output |
| --- | --- | --- |
| Supplied 32x32 metal texture | Native 4x | 128x128 |
| Supplied 64x64 tree texture | Native 4x | 256x256 |
| Same tree | 6x | 384x384 |
| Same tree | 8x | 512x512 |
| Same tree | 2K | 2048x2048 |
| Same tree | 4K | 4096x4096 |

All six had valid original alpha and byte-identical cache restoration; the real
production comparison route also passed. Original dump and game-file SHA256 stayed
unchanged. Reports/logs: `validation/local-only/seedvr2-integration/report.json`,
`worker.log`, `seedvr2-integration-tests.log`, `seedvr2-integration-live.log`.
Previous bundled workflows/code were saved in `validation/local-only/before-seedvr2-integration/`.

## Limits

Zero additional noise does not eliminate generative hallucination. Initial controlled
metal comparison showed fewer invented text/rings but still altered screw details.
The production tree output was inspected visually; numeric/fidelity checks cannot
prove semantic correctness or superiority in game/VR. 2K/4K are output dimensions:
the existing post-stage performs one learned 4x pass and final sizing; it does not
establish that every output pixel contains newly recovered detail. Memory budgets
and the SeedVR2 node's own resolution bounds remain enforced. No gameplay/VR check
or automatic replacement of installed textures was performed during validation.
