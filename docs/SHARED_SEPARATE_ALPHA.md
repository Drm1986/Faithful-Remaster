# Transparency and Separate Alpha — current behavior

Clean Heart, Strong Believer and Fruitful Seed automatically use the existing
`Faithful_Alpha_Workflow_API.json` for eligible cutouts. It processes original
opacity with `4x-UltraSharpV2.safetensors` and attaches the mask to RGB recovery.
No extra legacy alpha checkbox or inversion setting is required.

| Input / route | RGB behavior | Opacity behavior |
| --- | --- | --- |
| Opaque surface | Selected RGB route | Opaque; alpha inference can be skipped |
| Eligible binary/antialiased cutout | Existing mode-specific RGB recovery | Existing Separate Alpha mask, validated and retained |
| Nonuniform-color continuous-alpha texture | RGB recovery can run independently | Original continuous alpha at final size |
| Explicit/detected effect or glow | Protected recovery | Original opacity |
| Flat-color continuous-alpha effect in Clean | Protected recovery | Original opacity |
| Recognized white-opacity lettering in Strong/Fruitful | Alpha-defined RGB reconstruction; no diffusion glyph redraw | Processed mask with straight/premultiplied color convention |
| Protected thin recovery or explicit source-alpha route | Specialized safeguard | Source contract |

The rules depend on pixel data and selected material/route, not hardcoded game
filenames. A soft alpha channel alone does not mean the RGB must be resized only.
The existing effect detectors and explicit **Effect / Glow** classification still
protect appropriate inputs. External-command backends keep source-alpha behavior;
they cannot be assumed to run the shared ComfyUI graph.

Processed masks survive final 6x/8x/2K/4K sizing, saving, Compare and cache replay.
Flat/inverted/unrelated masks are rejected before replacing a previous output.
This is a coverage/shape floor, not proof of perfect edge quality. Continuous
source alpha is retained independently; it is not hardened into a binary mask.

Workflow/route/alpha content fingerprints distinguish old previews and cached
outputs. Refresh comparison after an upgrade; recreate existing game outputs
deliberately. Changes do not bulk-replace a pack automatically.

[General routing correction](GENERAL_RECOVERY_ROUTING.md)
 · [Output sizes](OUTPUT_SCALES.md)
 · [Troubleshooting](troubleshooting.md)
