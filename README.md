# Faithful Remaster

<p align="center"><img src="assets/faithful_remaster_icon_256.png" alt="Faithful Remaster texture restoration icon" width="144" height="144"></p>

**Current release: [v11.10.95](https://github.com/EmuDenXR/Faithful-Remaster/releases/tag/v11.10.95)**

A Windows workspace for live emulator texture replacement. Watch an emulator's dump folder, recover textures through ComfyUI, compare results and write replacements with the original filenames and folder mappings.

[Download Windows ZIP](https://github.com/EmuDenXR/Faithful-Remaster/releases/latest) · [Release notes](RELEASE_NOTES_v11.10.95.md) · [Setup tutorial](docs/GETTING_STARTED_TUTORIAL.md) · [Showcase video](https://www.youtube.com/watch?v=7NyKl2O9K_I&t=271s)

## What's new

- **Standalone backend connectivity:** fixes a missing SSL runtime data file that
  caused false Offline/Errno 2 status. Frozen validation now covers real API image
  upload, prompt submission and download. [Details](docs/FROZEN_BACKEND_CONNECTIVITY.md).

- **General recovery routing fixes:** retain processed stencil alpha, and recover
  Clean Heart RGB on nonuniform-color continuous-alpha textures. Shared rules apply
  by pixel data, with protected effects retained. [Scope and tests](docs/GENERAL_RECOVERY_ROUTING.md).

- **Standalone Windows fix:** Python, Tk and Pillow are now included in the Windows
  ZIP. Fixes the "Python was not found" error from the old launcher-only download.

- **Integrated app icon:** the new texture-restoration mark is ready in the EXE,
  app header, window/taskbar and desktop shortcut assets. No manual icon selection.

- **Fruitful Seed:** official SeedVR2 3B FP8, zero input/latent noise and automatic source-relative 4x. Invented details remain possible.
- **Separate Alpha in all three profiles:** eligible cutouts use the existing UltraSharpV2 alpha workflow. Processed masks survive final sizing, saving, Compare and cache replay. Continuous-opacity/glow effects remain protected.
- **Native 4x, 6x, 8x, 2K and 4K:** preserve aspect ratio and mappings, using the existing learned SR/final sizing stage and memory limits.
- **Custom routing:** choose a main workflow, size threshold and small-texture fallback. Compare tests each profile independently.
- **Texture Manager refresh:** preserve selection and scroll position during live updates; compare and recreate selected textures.
- **Safeguards:** protected effects, lettering and tiny strips; explicit SR failures instead of silent resize-only success; experimental Material Lab previews with a Quality Gate.

## Documentation

Start with the [maintained documentation index](docs/README.md): installation, exact models/nodes, emulator folders, routing, alpha, output sizes and troubleshooting. Older experiment notes are [archived](docs/archive/README.md). Online guides can be corrected after a release; files inside an existing ZIP remain that release's snapshot.

## Choose a profile

| Profile | Intended use |
| --- | --- |
| Clean Heart | Conservative recovery and cleanup |
| Strong Believer | Stronger faithful detail recovery |
| Fruitful Seed | Generative recovery; inspect for invented details |

No profile is best for every asset. Compare originals and candidates, especially text, faces, UI, atlases and repeating surfaces. More pixels or sharper edges do not establish faithful detail recovery. Review replacements in game/VR.

## Install / upgrade

1. Extract the Windows ZIP into a new folder. Keep your previous version for rollback.
2. Keep the entire extracted folder together, including DLLs and runtime/data folders.
3. Open **Faithful Remaster.exe** or **Run Faithful Remaster.cmd**. **The Windows release needs no separate Python installation or PATH changes.** A source checkout still needs Python/Tkinter and `py -m pip install -r requirements.txt`; use its CMD launcher.
4. Install/configure ComfyUI and the models below. Start its API, normally `http://127.0.0.1:8188`.
5. Create/discover a game profile, set Dump and Load/Replacement folders, choose a mode, validate the profile and test ComfyUI before **Start Watching**.

Existing settings remain under AppData. Restart the app after upgrading. Refresh comparison to regenerate older previews. Use Recreate selected deliberately for existing replacements; this release does not bulk-replace game textures on launch.

## ComfyUI and models

ComfyUI, custom nodes and weights are installed separately. No models, game textures, ROMs or user profiles are bundled.

- [Full model requirements](docs/COMFYUI_MODEL_REQUIREMENTS.md) and [official ComfyUI](https://github.com/comfy-org/ComfyUI).
- Fruitful requires [ComfyUI-SeedVR2_VideoUpscaler](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) and its Python requirements. Restart ComfyUI after installation.
- Put `seedvr2_ema_3b_fp8_e4m3fn.safetensors` and `ema_vae_fp16.safetensors` from the [official model repository](https://huggingface.co/numz/SeedVR2_comfyUI/tree/main) in `ComfyUI/models/SEEDVR2/`. The bundled Fruitful path no longer uses the old built-in INT8 nodes.
- Clean Heart, Strong Believer and Separate Alpha retain their existing upscaler/checkpoint/ControlNet requirements; install what your selected route needs.

## Resolution and alpha

Native output is automatic 4x: 32x32 becomes 128x128; 64x64 becomes 256x256. 6x/8x use exact source multiples. 2K/4K target the long edge while preserving aspect ratio. The global source-size gate for 4K remains; an explicit Texture Manager Recreate at 4K can override it. Memory budgets and node size limits still apply.

Cutouts use the existing Separate Alpha workflow on original opacity, attached after RGB inference. Continuous opacity, detected glows, protected lettering and thin recovery retain specialized safeguards. Invalid masks or failed requested SR preserve the previous output.

[Shared alpha and tests](docs/SHARED_SEPARATE_ALPHA.md) · [Fruitful limits](docs/FRUITFUL_ZERO_NOISE.md) · [Custom routing](docs/CUSTOM_SIZE_ROUTING.md)

## Supported profiles

Dolphin, PPSSPP, PCSX2, DuckStation, Azahar/Citra, RMG/Project64 and Flycast, with configurable dump/replacement paths. Batch Queue, Texture Manager and quarantine tools help audit existing packs.

## Validation and development

**193 automated tests passed**, including Tk UI, general routing, alpha, effects, stencils, caches and fail-closed SR/Material Lab behavior. Real isolated Worker runs covered Fruitful output sizes and cutout alpha/Compare/cache in all three modes, plus the reported resize-only cases at 4x/8x. Original game/dump files were unchanged. These checks do not prove visual superiority; gameplay/VR review remains necessary. Local test textures/screenshots are not distributed.

```powershell
py -m unittest discover -s tests -p "test_*.py"
```

Main app: `faithful_remaster.py`; integration: `faithful_universal.py`; graphs: `workflows/`; documentation: `docs/`. Older guides record historical behavior; current release notes and current guides take precedence.

[Reproducible standalone Windows build and startup verification](docs/WINDOWS_STANDALONE.md)

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [License](LICENSE)
