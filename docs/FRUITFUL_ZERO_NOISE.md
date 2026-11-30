# Fruitful Seed — current setup

Select **Fruitful Seed** in Dashboard/Profiles, or as a Custom routing main/fallback.
The bundled mode uses the official numz SeedVR2 extension, not the older built-in
ComfyUI INT8 workflow found in archived experiments.

| Setting | Bundled value |
| --- | --- |
| DiT | `seedvr2_ema_3b_fp8_e4m3fn.safetensors` |
| VAE | `ema_vae_fp16.safetensors` |
| Seed | 42 |
| Input / latent noise scale | 0 / 0 |
| Native size | Automatic original-source 4x |
| Color correction | None |
| VAE encode/decode tiling | 512 with 128 overlap |
| DiT memory handling | CPU offload, 24 blocks swapped, SDPA |

[Install the required models/nodes](COMFYUI_MODEL_REQUIREMENTS.md). The tested
extension was v2.5.24. Its requirements belong in ComfyUI's Python environment.
Restart ComfyUI after installation. The missing-node/model error must be resolved;
the app does not silently substitute the old native INT8 implementation.

The normal 4x size is derived from the input: 32x32 -> 128x128; 64x64 -> 256x256.
Production also supports [6x/8x/2K/4K](OUTPUT_SCALES.md) through the existing final
resolution stage. Compare modes stays at native 4x and bypasses size diversion.
Standalone experimental UI graphs may have different settings: inspect their
nodes rather than treating them as the current live mode.

Cutout opacity uses [Separate Alpha](SHARED_SEPARATE_ALPHA.md); continuous opacity,
effects, white stencils and thin recovery retain their specified safeguards.

Zero extra noise **does not eliminate hallucination**. Source-limited text, faces,
small graphics and repeating textures can still change. Higher resolution, a
different quantization or a larger model is not automatically a faithful upgrade.
Compare against the original and check the game/VR result before processing a pack.

The earlier controlled comparison changed both implementation and quantization,
so its reduction in invented markings cannot be attributed to zero noise alone.
[Validation / limits](GENERAL_RECOVERY_ROUTING.md).
