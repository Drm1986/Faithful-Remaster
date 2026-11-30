> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Native SeedVR2 3B INT8 test - 28 October 2026

The user installed `seedvr2_3b_int8_convrot.safetensors` (3,458,259,704 bytes) and `seedvr2_ema_vae_fp16.safetensors` (501,324,814 bytes). Local ComfyUI advertised both files and completed the native-node workflow. No custom nodes were installed by this test.

- Original stone: `tex1_256x256_bc84208656b0391e_14.png`, 256 x 256.
- Output: 1024 x 1024, 4x, seed 42, one step, CFG 1, Euler / Simple, denoise 1.
- Tiled VAE: 512 tiles, 128 overlap. Color correction: none, matching the bundled official image template.
- Wall time: **16.934 seconds**, including upload and polling. One first-run measurement is not steady-state live throughput.
- Source alpha restored independently at final resolution; opacity contract passed. Original dump and installed replacement hashes were unchanged.

The baseline was the existing 4096 output resized to 1024 for controlled inspection. This was not a freshly generated CH/SB benchmark.

| Result | Fine-detail change | Low-frequency shift | Gate |
| --- | ---: | ---: | --- |
| Raw SeedVR2 | +1.122 | 4.784 | Keep baseline: structure/color shift |
| Baseline-protected selective mix | -0.258 | 0.806 | Keep baseline: local fine-detail regression |

The raw output introduces stronger relief/contrast and alters surface appearance. More high-frequency content is not proof of recovered authentic detail. No result was applied and there is no automatic SeedVR2 production route yet.

Open `workflows/SeedVR2_3B_INT8_UI.json` in ComfyUI to use the copied official native template with seed 42. Select an original dump in Load Image, use 4x first, and save to a separate preview folder. The API version is `workflows/SeedVR2_3B_INT8_API.json`. Models remain in ComfyUI's model folders, outside this project. The UI template was prepared from the locally installed official package; the equivalent API graph was the path actually executed.

Repeat the test explicitly, without replacing game textures:

```powershell
py -3 tools/test_seedvr2.py --source 'ORIGINAL_DUMP.png' --baseline 'CURRENT_OUTPUT.png'
```

Protected glows/effects are rejected by this test runner. Local output/report:

`validation/local-only/seedvr2/1a30b22e23d243018a6cb6738cbe0ae2/`

This is a standalone evaluation added after the 11.10.82 source ZIP was built; that ZIP does not contain these newly added SeedVR2 files.
