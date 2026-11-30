> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# White logo / registered mark recovery — 11.10.86-dev

For the supplied 64×64 Nintendo-logo texture `CONKER BFD#1B9BE422#4#1_all.png`, source R/G/B values exactly equal original alpha. It is a white opacity-defined stencil, stored with color following opacity. SeedVR2 redrew the small ® as a ring in RGB even though the Separate Alpha output still contained the R. The existing source-detail floor passed the overall image and did not detect this tiny semantic change.

Fruitful Seed now detects this narrowly defined pixel contract before inference. It runs **only the existing UltraSharpV2 Separate Alpha branch**, then reconstructs white RGB to follow the resulting opacity using the same stored source convention. This preserves a mark present in the mask; it does not draw a new R, select a font, replace the logo or apply a contour filter. Native 4x dimensions and texture placement are retained.

The rule requires transparency, sufficient near-opaque white foreground and meaningful intermediate alpha samples. Every visible source pixel must match either white RGB or RGB equal to alpha, within rounding tolerance. Colored/shaded logos, other profiles, protected effects, continuous/uncertain masks and ambiguous binary masks do not opt in. No filename or game-specific match is used. This heuristic does not promise recovery of a mark absent from the original or erased by the alpha upscaler itself.

Production and Compare modes share the rule. Cache identities include the detected source convention and policy version; cached RGB must agree with opacity under that contract before restoration. This catches generated dark holes even if global alpha coverage is valid. Other Fruitful routes, thin-texture recovery and Material Lab's mandatory Quality Gate remain unchanged.

## Actual local result

The real worker submitted one alpha SR job to local ComfyUI, with no KSampler or SeedVR2 model nodes. Final output was **256×256**. The processed alpha was byte-identical to the prior Separate Alpha result, while visible white RGB followed it and the registered R was legible on black. A second worker restored the same PNG byte-identically with inference blocked. Original/game files were unchanged. This was inspected as an image, not tested in gameplay or automatically applied to the game.

Report and comparison: `validation/local-only/white-logo-recovery/5cce30511a8e4fa595c822a0572bcb9d/report.json` and `comparison.png` in that folder.

Restart **Run Faithful Remaster.cmd**, select Fruitful Seed and **Recreate selected textures** for the older logo output. Ordinary watching does not automatically replace existing files. No additional control or model download is required.

```powershell
py -3 -m unittest discover -s tests -v
py -3 tools/test_white_logo_recovery.py
```

**91 automated tests pass.** Tests cover source-contract detection, premultiplied/straight color conventions, exact processed-mask use, absence of diffusion, nonwhite/effect exclusions, production/preview integration and rejection of corrupted cached RGB. The live script requires these local Conker source/game files and an idle ComfyUI; it writes isolated workspace output only.
