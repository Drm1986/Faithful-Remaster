> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Strong Believer clarity recovery — 11.10.88-dev

Launch **Run Faithful Remaster.cmd**, select **Strong Believer** in the game profile, save it, and use **Recreate selected textures** for the old outputs. An older running instance must be closed first. The active profile is not silently switched; the saved profile inspected during development was still Fruitful Seed. No new profile or tuning panel was added. Choose the game you intend to test before recreating.

## What changed

The normal opaque path still uses Strong Believer's UltraSharp-led hybrid, RealESRGAN cleanup donor, checkpoint, ControlNet, seed and sampler settings. The final stage now keeps the native hybrid as its detail reference. SDXL supplies only a bounded low-frequency appearance correction; a luma-detail adjustment operates within the native 3×3 RGB range. The native one-pixel outer band and native alpha remain unchanged by that shader. This reduces VAE-induced detail replacement without allowing new out-of-range sharpening halos. Source texture dimensions, aspect and coordinates remain 4x-native by default.

This is primarily **detail preservation and local contrast**, not a new trained model or reconstruction of true high-resolution information absent from the original. The SDXL contribution is deliberately small. In the inspected opaque Conker samples the visual difference is modest; the larger improvement comes from corrected small-texture/alpha routing.

The old unsharp shader also evaluated `smoothstep(0, threshold, value)` with threshold zero. Equal edges are undefined by the [Khronos reference](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/gl4/smoothstep.xml). The replacement does not use that operation. This is a shader correctness finding, not proof that it caused every reported blurred output.

Small-source handling in the ComfyUI Strong Believer route:

- Short side **8–31 texels**: direct native 4x UltraSharpV2 RGB SR, avoiding a low-resolution VAE encode/decode roundtrip. Square opaque 8×8 textures are no longer rejected by the generic tiny filter.
- Thin originals with short side below 16 and aspect >=2:1: retain Strong Believer's own UltraSharp model and source alpha, with strict source/local detail checks. If model SR loses source detail, source-texel recovery is used. This does not change Fruitful's existing thin-model choice.
- Non-stencil transparent inputs: native RGB SR plus original opacity. Continuous alpha alone no longer prevents Strong Believer RGB inference.
- Verified white opacity-defined logos: existing Separate Alpha model, white reconstruction following the verified source color/opacity convention. Its mask is validated and retained; no text or R glyph is redrawn by diffusion.
- Explicit Effect / Glow tags, fully transparent images and detected neutral radial glows retain protected source recovery. External-command backends retain their prior protected-alpha behavior and do not inherit native stencil assumptions.

Source-detail checks now also guard Strong Believer output and cache restoration. Small/thin recovery uses local checks; ordinary opaque output uses the existing catastrophic-loss floor. Stencil cache RGB must agree with its alpha convention. These checks are safeguards rather than universal aesthetic or semantic quality approval. Material Lab's mandatory Quality Gate is unchanged.

## Actual tests

Stage ablation: five opaque Conker textures (eye, wood, masonry, water and cartoon artwork), native 4x with fixed existing model/sampling parameters. The native hybrid, VAE roundtrip and full baseline were tested separately. A weak correction was inspected and rejected as an insufficient clarity change; two stronger bounded variants were then compared. The released variant used detail gain 1.1, low-frequency influence 0.12 and a pre-influence tone bound of 0.025.

| Opaque sample | Baseline fine-band energy | Updated | Baseline source-grid RGB error | Updated |
| --- | ---: | ---: | ---: | ---: |
| Eye | 4.1070 | 4.1467 | 3.7178 | 2.8766 |
| Wood | 2.0474 | 2.2326 | 4.9438 | 4.2147 |
| Masonry | 1.6370 | 1.7168 | 3.9466 | 3.2860 |
| Water | 0.7908 | 0.8181 | 3.4548 | 2.3526 |
| Cartoon | 4.5560 | 4.6039 | 4.9401 | 3.2734 |

Fine-band energy is a contrast measure, **not a recovered-detail or quality score**. Lower source-grid error means closer source consistency, not proof of better aesthetics. All five candidates passed the strict source/local detail floor. Comparing actual GPU output to the native-hybrid reference found **zero local-range violations and zero native-border differences** after PNG rounding in these five cases.

Final production validation ran the actual updated `Worker.process_one` on ten supplied Conker originals. Each completed one ComfyUI job, validated opacity and restored the cached PNG byte-identically with inference blocked. The normal opaque shader path, small/continuous SR, thin UltraSharp recovery and white stencil branch all executed. Grass retained its previous Strong Believer UltraSharp RGB; it was not switched to RealESRGAN. Nine outputs used exact source opacity; the white logo retained its validated processed Separate Alpha mask. Source and game-output hashes were unchanged.

Evidence:

- First ablation: `validation/local-only/strong-detail-ablation/6aa065ca6d154271a0c85ba77cd7b336/`
- Candidate selection and range checks: `validation/local-only/strong-detail-ablation/94e8b3bf4d894cc49e39c7694afd5847/`
- Final ten-worker/cache test: `validation/local-only/strong-detail-integration/bb88c06677c947dfabebb0b6870dad55/report.json`
- `comparison.png` and `comparison_focus.png` beside the final report show Original / old Strong Believer / updated Strong Believer at equal scale.

**124 automated tests passed**, including graph-model invariants, independent UI shader links, small opaque/continuous-alpha execution, stencil integration, explicit glow protection, external-backend compatibility, bad-output rejection and the prior Texture Manager/UI regressions. Native API rendering was exercised on ComfyUI; the flattened UI JSON was structurally validated, not manually queued through the browser frontend.

No game output was automatically applied. Gameplay sharpness, flicker across animation frames, actual UV usage and mipmap/tile behavior remain untested. The evidence does not establish equivalent improvement on Prince of Persia or every older game. Explicit larger output-resolution requests remain separate from the native 4x test.

## Repeat and rollback

```powershell
py -3 -m unittest discover -s tests -v
py -3 tools/test_strong_detail_ablation.py --variants baseline,detail_crisp,detail_crisp_high
py -3 tools/test_strong_detail_integration.py
```

Live scripts write to isolated workspace folders and join ComfyUI's queue without interrupting existing work. The production script expects the supplied local Conker originals and the recorded prior comparison directory. It does not overwrite the game's Load directory.

Prior API/UI are preserved byte-for-byte in `workflows/baselines/Strong_Believer_11.10.87_API.json` and `workflows/baselines/Strong_Believer_11.10.87_UI.json`. To restore the old workflow, close the application and copy those files over `workflows/Faithful_RGB_Workflow_API_Strong_Believer.json` and `workflows/Faithful_RGB_Workflow_UI_Strong_Believer.json` respectively. Current files use the same public filenames and profile name; cache route identities were updated, while pre-existing game outputs still require explicit Recreate to change.
