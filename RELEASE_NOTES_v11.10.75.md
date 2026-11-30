# Faithful Remaster v11.10.75 — Material-Aware Structure Lock

## New
- **Material-specific diffusion tuning**: Wood, Fabric, Metal, Plaster, Stone, Ground and Skin now use individual conservative ControlNet/denoise settings while retaining the selected Balanced / Material Rich / Aggressive style. Stone retains the settings tested in v11.10.73.
- **Structure Lock** in Dashboard > Material detail recovery: an opt-in-style safeguard (enabled by default when an enhanced detail style is selected) that keeps low-frequency original layout and broad color/shadow structure while preserving fine AI-generated microtexture. Disable it for maximum artistic freedom.
- Applies on the main 4x RGB result before optional learned 4K SR and alpha handling. It does not perform a new ComfyUI job or add model dependencies.
- Built-in guards skip UI/Text, Mixed Atlases, alpha-bearing inputs, grayscale masks and oversized inputs. No permanent deletion or Create Rules changes.
- Live Logs show whether Structure Lock was applied or safely skipped and the selected strength.
- Cache pipeline/version keys and per-profile saved settings distinguish locked and unlocked outputs.

## How to test
1. Select a representative stone texture in Texture Manager and keep its existing output for visual reference.
2. Set **Strong Believer → Material Rich → Stone**, enable **Structure Lock**, then use Recreate Selected (selected-only; Start Watching not needed).
3. Disable Structure Lock and recreate the *same* texture; compare edges, colors and added micro-detail at the same resolution, then compare inside the emulator.
4. Repeat with Wood or Fabric for material-specific sampling. For stronger image changes try Aggressive Reconstruction, but check for false details and tiling seams.

## Limits
- Not a new AI restoration model. This pass improves control/fidelity of existing diffusion results and **does not create new detail** on its own. Changes can be subtle; visually evaluate real ComfyUI output.
- CPU blending on the 4x intermediate adds a small amount of processing/RAM; it is skipped on large/alpha/atlas textures.
- The package is Python source-based, launched via `run_gui.bat`; no new Windows EXE has been compiled.
- GUI launch, syntax, material graph parameter changes, blending and safety checks were tested locally. ComfyUI + RTX 5080 texture rendering was not tested in this environment.
