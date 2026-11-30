> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Clean Heart / Strong Believer / Retro Recovery — actual Conker comparison

Ten original Conker textures were compared at native 4x: grass, coin, Nintendo logo, eye, wood, masonry, water, cartoon artwork, colored UI and flame. **32 real ComfyUI jobs completed without errors.** Clean Heart and Strong Believer used their bundled common seed `531012038478315`, checkpoint, ControlNet, sampling settings and shaders. Retro Recovery used direct UltraSharpV2 and has no random seed. Identical source opacity was attached at final dimensions in every case, to isolate RGB appearance. Source hashes stayed unchanged and no game output was written.

There are two sets of results because the current application routes some transparent images away from their full workflows:

- **Application comparison:** Clean Heart / Strong Believer processed all ten samples through the actual `Worker.process_one` in isolated app-data/output folders. Each ran six AI jobs: five full workflows on opaque textures and one SR-only job on the binary-alpha grass. Coin, logo, colored UI and flame used the existing protected-source route without AI. Retro Recovery ran ten standalone SR jobs; it is not a registered application profile.
- **Full-workflow comparison:** The actual bundled CH/SB graphs also ran on those five diverted samples, ten additional jobs. Full opaque outputs were reused from the application run. Retro outputs were reused unchanged. This separates the graph's behavior from application protection rules.

## Findings

**Retro is visually closest to Strong Believer and is not a new class of recovery.** Both rely heavily on UltraSharpV2. On the grass, the application's Strong Believer SR-only result and Retro had **pixel-identical RGB**. The full Strong Believer graph differed because it included the hybrid/shader/refinement path.

On wood, water and cartoon artwork, Retro generally retained more of the original source variation. Strong Believer introduced a modest cleanup/softening blend; in the inspected samples it offered a useful balance without a major change of style. Clean Heart changed these textures more strongly: crisper tree grooves, stronger water highlights and smoother/bolder cartoon contours. That can look cleaner, but it also changes source markings; extra sharpness is not evidence of genuine recovered detail.

Coin and colored-UI differences in the application view primarily expose **routing**, not a wholly superior model: current CH/SB protections returned bilinear source recovery, while Retro applied learned SR. The Nintendo mark is best handled by the existing white-stencil route, rather than using a model to interpret the letter. Flame results need in-game/animation review even with source opacity preserved.

| Source-consistency measure, mean across ten samples | Clean Heart | Strong Believer | Retro Recovery |
| --- | ---: | ---: | ---: |
| Application: visible RGB error reduced to source grid | 7.1533 | 4.9594 | 2.3956 |
| Full workflows: same error | 9.3487 | 5.6297 | 2.3956 |
| Application: strict local floor passed | 9/10 | 10/10 | 9/10 |
| Full workflows: strict local floor passed | 8/10 | 9/10 | 9/10 |

Lower pixel deviation indicates closer source consistency, not better aesthetics or more real recovered detail. The original has no available high-resolution ground truth, and an identity enlargement can trivially score well. These numbers therefore do not establish a universal winner, and no replacement was approved on their basis.

Practical recommendation from this sample: **retain Strong Believer as the balanced existing starting point; use direct UltraSharp SR selectively where the application currently falls back to source enlargement.** Clean Heart remains useful when its stronger cleanup is wanted. A separate Retro profile is not justified as a major model-quality upgrade by these results alone. A substantially different recovery path still needs a different tested model/training target, not merely a new name for UltraSharpV2.

## Files

Evidence directory: `validation/local-only/recovery-modes-comparison/049afbe83de042e08534dbb94dde42e0/`

- `application_comparison.png`: Original / actual Clean Heart / actual Strong Believer / standalone Retro, all ten samples.
- `application_comparison_focus.png`: grass, wood, water and cartoon artwork.
- `full_workflow_comparison.png` and `_focus.png`: the full graphs with application routing removed from the comparison.
- `report.json`: per-texture metrics, selected routes, worker logs, input hashes and all output paths.

Run `py -3 tools/compare_recovery_modes.py` with the supplied local Conker originals and idle ComfyUI to repeat. It preserves production settings and game files; all generated data is isolated in the workspace. The test reused full opaque outputs between views to avoid duplicate inference. Timing includes warm-up/cache effects and is not a controlled speed benchmark. Gameplay, animated frames, UV use and mipmap/tile continuity were not validated.
