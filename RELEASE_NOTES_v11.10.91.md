# Faithful Remaster v11.10.91

This Windows release updates the published v11.10.43 build with the current
three-profile texture recovery pipeline and Texture Manager improvements.

- **Fruitful Seed:** official SeedVR2 3B FP8, both extra noise scales zero,
  automatic source-relative 4x. This reduces some invented detail; it does not
  eliminate hallucination.
- **Separate Alpha:** Clean Heart, Strong Believer and Fruitful cutouts use the
  existing UltraSharpV2 alpha workflow. Processed masks survive final sizing,
  Compare and cache replay. Continuous-opacity/glow effects retain source protection.
- **Output sizes:** native 4x, exact 6x/8x and aspect-preserving 2K/4K targets.
  Larger outputs use the existing learned-SR/final sizing stage and memory limits.
  The global source-size gate for 4K remains; an explicit per-texture 4K request bypasses it.
- **Custom routing:** choose the main profile and divert small originals to another
  profile at a user-selected threshold. Compare modes tests each profile independently.
- **Texture Manager:** selection/scroll-preserving refresh, cached comparison previews,
  protected small-texture/lettering recovery and clearer SR failure behavior.
- **Material Lab:** experimental previews retain the Quality Gate and backups;
  a sharper-looking generated result is not proof of fidelity.

## Install / upgrade

Extract the Windows ZIP into a new folder. Install Python with Tkinter, run
`python -m pip install -r requirements.txt`, then open `Faithful Remaster.exe`
or `Run Faithful Remaster.cmd`. Keep the launcher next to the included Python files.
The EXE is a small native launcher; Python, ComfyUI and model weights are separate.
Existing settings remain under AppData. Keep your previous version for rollback.

Fruitful now requires the official
[ComfyUI-SeedVR2_VideoUpscaler](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler)
custom nodes and their requirements. Restart ComfyUI after installing them. Put
`seedvr2_ema_3b_fp8_e4m3fn.safetensors` and `ema_vae_fp16.safetensors` in
`ComfyUI/models/SEEDVR2/`. Clean Heart, Strong Believer and Separate Alpha retain
their existing model requirements; see docs/COMFYUI_MODEL_REQUIREMENTS.md.

Restart Faithful Remaster and Refresh comparison to regenerate old previews.
Use Recreate selected deliberately for existing replacements. This update does
not bulk-replace installed game textures on launch.

## Validation and limits

188 automated tests passed, including Tk UI, routing, alpha, caches and failure
handling. Real isolated Worker runs tested Fruitful at native 4x, 6x, 8x, 2K and
4K; cutout Separate Alpha passed native 4x/8x, production Compare and byte-identical
cache restoration in all three modes. Original dump/game files were unchanged.

These checks establish execution, dimensions and mask/cache contracts. They do not
establish visual superiority in every game. Small text, faces, atlases and tiny
textures remain challenging, particularly with generative Fruitful processing.
2K/4K dimensions do not imply newly recovered detail at every pixel. Gameplay/VR
validation is still required. No models, texture dumps, game assets, user profiles,
caches or local diagnostic screenshots are included in the package.
