> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Conker grass detail loss — 11.10.85-dev

The supplied original `CONKER BFD#12866657#2#1#4FD5E9D1_ciByRGBA.png` is **32×12**, with binary alpha and dense visible grass texels. The current game replacement was 128×48: SeedVR2 replaced the grass interior with a smooth green surface. Its alpha broadly followed the silhouette, so alpha coverage checks alone accepted it. The old N64 strip detector required aspect 20:1; this image is only 2.67:1.

## Corrected live behavior

- Fruitful Seed textures whose short side is below 16 texels and aspect is at least 2:1 use the installed `RealESRGAN_x4plus.safetensors` at native 4x. No diffusion sampler, learned-alpha alteration, extra contour filter or new user settings are added. This policy works with per-texture Fruitful overrides and outside the N64 profile, and is shared by Compare modes. It bypasses the generic tiny-opaque skip for this recovery class.
- Original alpha is attached after processing, exactly preserving binary coverage at 4x. A source-detail check measures RGB differences between neighboring visible original texels against candidate RGB reduced back to source resolution. Transparent pixel colors do not count. Thin recovery checks the entire image and 8×8 source regions with enough visible evidence; candidate/source gradient magnitude must retain at least 0.60 and alignment must reach 0.15. Flat original regions require no invented detail.
- If SR loses that evidence, thin recovery uses original RGB texels enlarged with nearest sampling, plus source opacity. It then validates again. This is a faithful fallback, not a claim of added detail. A backend failure still keeps existing output; it does not get reported as successful AI processing.
- Other Fruitful outputs receive a conservative catastrophic-loss floor on the whole source image (magnitude ratio >=0.35, alignment >=0.10 where there is measurable source detail). Failed candidates are not committed. These are source-consistency checks, not proof of aesthetic improvement, fine-detail preservation at every scale or original game semantics. Material Lab's mandatory Quality Gate remains unchanged.
- Cache fingerprinting includes the detail-floor policy and thin route. Cache images must pass opacity and source-detail checks before restoring over output. Existing-output/processed-log policies still require **Recreate selected textures** to reconsider older files. No global cache clearing is needed.

## Actual local test

The actual worker ran the corrected route with RMG settings and the supplied original. **RealESRGAN passed every strict region**, so source-texel fallback was not needed for this texture. Output remained **128×48** with exact original alpha. No SeedVR2 sampler ran. The second worker restored the PNG byte-identically with backend calls blocked. Original and game-output hashes were unchanged.

| Whole-source measurement | Old game output | Conservative SR |
| --- | ---: | ---: |
| Detail magnitude relative to original texels | 0.1551 | 1.3464 |
| Gradient alignment | 0.1089 | 0.8528 |
| Strict floor | Rejected | Passed, including every measured local region |

Magnitude above 1 is not a quality score or recovered-detail percentage; it may include SR sharpening. Visual inspection of the source/output comparison confirms retained grass variation, while the old result is nearly uniform. **The new result has not been tested in gameplay or automatically applied to the game.**

Evidence: `validation/local-only/thin-texture-recovery/2a183748398442218a9ad8134c787567/report.json` and `comparison.png` in the same directory. The raw SR image and submitted graph are retained there for diagnosis.

## Run and test

Close the running older build, launch **Run Faithful Remaster.cmd** from this updated folder, select **Fruitful Seed**, then choose the affected originals in Texture Manager and use **Recreate selected textures**. Merely changing the profile does not replace existing images. Keep reviewing tiled/animated surfaces in-game; no automatic repeat wrapping or UV changes are introduced.

```powershell
py -3 -m unittest discover -s tests -v
py -3 tools/test_thin_texture_recovery.py
```

**80 automated tests pass**, including flat and local-detail regression rejection, transparent-RGB exclusion, fallback exactness, production/preview routing, opaque tiny-strip eligibility, bad-cache rejection and preservation of existing output on failure. The live test expects these local Conker source/game paths and an idle ComfyUI; it writes only isolated workspace output.
