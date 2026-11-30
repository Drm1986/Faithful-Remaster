# ComfyUI models and nodes — v11.10.95

These filenames were checked against the bundled live API graphs. Models and
ComfyUI are separate from the standalone Faithful Remaster runtime.
Experimental workflow folders can require additional models not listed here.

## Required files

Paths below are relative to your **ComfyUI** directory, not Faithful Remaster.

| Exact workflow filename | Folder under `ComfyUI/models/` | Used by |
| --- | --- | --- |
| `4x-UltraSharpV2.safetensors` | `upscale_models/` | Strong RGB, shared Separate Alpha, Clean hybrid and additional SR/protected routes |
| `RealESRGAN_x4plus.safetensors` | `upscale_models/` | Clean RGB, Strong hybrid and strip/recovery routes |
| `controlnet-tile-sdxl-1.0.safetensors` | `controlnet/` | Clean/Strong full RGB graphs |
| `dreamshaperXL_lightningDPMSDE.safetensors` | `checkpoints/` | Clean/Strong full RGB graphs |
| `seedvr2_ema_3b_fp8_e4m3fn.safetensors` | `SEEDVR2/` | Fruitful Seed DiT |
| `ema_vae_fp16.safetensors` | `SEEDVR2/` | Fruitful Seed VAE |

Clean/Strong protected cutout or small-texture routes may bypass their SDXL pass.
Install the full selected mode's requirements rather than relying on one sample
that happens to take a shortcut. Fruitful also needs UltraSharpV2 for cutout alpha
and the existing larger-output SR stage. The old built-in SeedVR2 INT8 filenames
are not the current bundled Fruitful setup.

## File sources

| Artifact | Download / source |
| --- | --- |
| UltraSharpV2 | [Author's file](https://huggingface.co/Kim2091/UltraSharpV2/blob/main/4x-UltraSharpV2.safetensors) |
| RealESRGAN safetensors used by the JSON | [Converted-file publisher](https://huggingface.co/GraydientPlatformAPI/safetensor-upscalers/blob/main/RealESRGAN_x4plus.safetensors); [upstream Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) |
| Tile SDXL | [Xinsir original file](https://huggingface.co/xinsir/controlnet-tile-sdxl-1.0/blob/main/diffusion_pytorch_model.safetensors) |
| Checkpoint with the exact bundled filename | [File publisher](https://huggingface.co/oguzm/dreamshaper-xl-lightning-dpmsde/blob/main/dreamshaperXL_lightningDPMSDE.safetensors); [DreamShaper author/model family](https://huggingface.co/Lykon/dreamshaper-xl-lightning) |
| SeedVR2 3B FP8 | [Official node-model file](https://huggingface.co/numz/SeedVR2_comfyUI/blob/main/seedvr2_ema_3b_fp8_e4m3fn.safetensors) |
| SeedVR2 VAE | [Official node-model file](https://huggingface.co/numz/SeedVR2_comfyUI/blob/main/ema_vae_fp16.safetensors) |

The original Xinsir file may be renamed to the expected
`controlnet-tile-sdxl-1.0.safetensors`; both names describe the same file format.
Changing `.pth` to `.safetensors` is **not** a format conversion. Upstream
Real-ESRGAN's `.pth` requires intentional updates to affected API routes if used
instead of the supplied safetensors artifact. A differently named DreamShaper
checkpoint is not automatically the exact DPMSDE artifact used by this bundle.
Follow the relevant model publisher's licensing and usage information.

## ComfyUI nodes

- Install [ComfyUI](https://github.com/comfy-org/ComfyUI) and its requirements;
  [ComfyUI documentation](https://docs.comfy.org/) is the installation reference.
- Clean/Strong full graphs need the built-in SDXL/ControlNet/SR nodes and
  [GLSLShader](https://docs.comfy.org/built-in-nodes/GLSLShader). A missing shader
  node requires a compatible current ComfyUI and its dependencies, not a model file.
- Fruitful needs the official [ComfyUI-SeedVR2_VideoUpscaler extension](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler)
  and **its** Python requirements. Install those into ComfyUI's Python environment,
  not into Faithful Remaster's bundled runtime. The tested extension was v2.5.24.
- Required extension nodes: `SeedVR2LoadDiTModel`, `SeedVR2LoadVAEModel`,
  `SeedVR2VideoUpscaler`. The live graph also uses built-in `GetImageSize` and
  `ComfyMathExpression` for automatic 4x sizing.
- [ComfyUI-Manager](https://github.com/comfy-org/ComfyUI-Manager) can help manage
  extensions, but a GitHub repository link is not itself a model download.

## Check the setup

Restart ComfyUI after adding nodes/weights. Open only the UI JSON for the route
you intend to inspect; the app submits its API JSON. Resolve missing nodes and
model dropdowns, then run one test. **Validate Profile / Validate Selected** checks
configuration structure; a real successful ComfyUI job is still necessary.

Changing **Apply API to Selected Workflow Mode** edits a shared mode: every game
and override using that mode inherits it. Duplicate/create a custom workflow when
testing alternatives rather than assuming a per-game legacy path changes a built-in.
