> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Fruitful Seed — third live profile (11.10.86-dev)

Current development behavior: [Custom size routing](CUSTOM_SIZE_ROUTING.md) is available directly in Profiles, and original alpha is now restored in every workflow. The processed-alpha behavior described below is historical and is superseded by that policy.

Build 11.10.86 adds [white-stencil logo recovery](WHITE_LOGO_RECOVERY.md). White opacity-defined lettering uses the existing Separate Alpha branch and source-consistent white color instead of a SeedVR2 redraw. Other textures retain the routes below.

Build 11.10.85 adds [thin-texture recovery and a source-detail floor](THIN_TEXTURE_RECOVERY.md). Small strips use conservative non-diffusion SR with original alpha, rather than SeedVR2. Normal Fruitful RGB remains the native SeedVR2 graph, with a check for catastrophic source-detail loss before saving. The standalone SeedVR2 experiments are unchanged.

Launch `Run Faithful Remaster.cmd` from this updated folder, then choose **Fruitful Seed** in Dashboard > Processing mode or Profiles. Save the game profile. Texture Manager per-texture mode overrides also include Fruitful Seed. Existing output is preserved unless you explicitly recreate/overwrite it; use **Compare modes** first to review Original + Clean Heart + Strong Believer + Fruitful Seed. Comparison previews do not replace game output.

The third profile uses the proven native SeedVR2 graph (3B INT8, seed 42, one step, CFG 1, Euler / Simple) with the existing Separate Alpha workflow using UltraSharpV2. The RGB path has no contour repair, reference blending, edge guard or additional SR. For binary-alpha cutouts the processed alpha is attached after RGB generation and retained through final save and cache restore. Output is native **4x**; additional 2K/4K requests are ignored for this profile and the Dashboard resolution selector is disabled while it is selected.

Required local ComfyUI model files:

- `models/diffusion_models/seedvr2_3b_int8_convrot.safetensors`
- `models/vae/seedvr2_ema_vae_fp16.safetensors`
- `models/upscale_models/4x-UltraSharpV2.safetensors`

These were present on the tested local installation. No model is bundled or silently downloaded. Fruitful Seed requires a ComfyUI backend with the native SeedVR2 nodes. The editable UI graph is `workflows/Faithful_RGB_Workflow_UI_Fruitful_Seed.json`; the application submits the API file beside it and downloads final SaveImage node 4.

Protection contracts:

- Clean Heart / Strong Believer retain their source-alpha behavior. Fruitful Seed is an explicit profile opt-in, independent of retired global alpha controls.
- **Soft alpha no longer blocks Fruitful Seed RGB.** Confident antialiased cutout edges use the existing Separate Alpha workflow. Continuous/uncertain masks (including soft icons and flames) run native SeedVR2 RGB while final save attaches the original opacity at output dimensions. This conservatively avoids changing graded opacity. The unused learned-alpha branch is pruned for these jobs; SeedVR2 parameters and RGB are unchanged. Alpha shape is a heuristic, not a semantic UI/fire detector.
- Detected neutral luminance glows, fully transparent images and explicitly tagged Effect / Glow textures retain the protected source recovery route without AI. Opaque textures remain opaque. Clean Heart / Strong Believer soft-alpha behavior is unchanged. Existing automatic N64 Strip Safe routing still takes priority for strip textures.
- Missing, flat, inverted or substantially unrelated processed alpha is rejected. Coverage/shape checks are safeguards, not proof of aesthetic improvement. A failed job keeps an existing replacement. Original dumps are never processing destinations.
- Profile/cache fingerprints include alpha policy; old source-alpha caches cannot silently replace Fruitful's processed alpha. Workflow profile migration backs up the prior profile list under the app-data `migration_backups/11.10.83/` directory and retains custom routes.
- Material Lab's mandatory Quality Gate and Apply requirements are unchanged. The live profile does not certify that generated texture details are superior. Curled details inside opaque RGB and general tile continuity are not repaired by this deliberately plain workflow; review them visually and in-game.

## Actual integration validation

The real application's worker submitted Fruitful Seed to local ComfyUI for the supplied Mario star: **32×32 → 128×128**. Final RGB and alpha were pixel-identical to the previously proven standalone SeedVR2 + Separate Alpha result. Processed alpha differs from nearest-enlarged original alpha, confirming final save did not substitute the original mask. A second worker restored the cached output with inference explicitly blocked; the PNG was byte-identical. The source hash stayed unchanged. No game replacement was made.

Local report: `validation/local-only/fruitful-integration/616a8f717a994951b7aa60907621cf03/report.json`.

**70 automated tests pass** in 11.10.84 (64 in 11.10.83). The soft-alpha correction adds coverage for antialiased edges, native SeedVR2 on continuous alpha, matching preview/cache routes, protected glow/manual effect overrides and cache versioning. This does not establish quality across all games, large textures, animation frames or tiled gameplay surfaces.

## Conker soft-alpha regression (11.10.84)

All seven reported Conker originals completed through the real Fruitful worker on local ComfyUI, **one AI job each**, with unchanged native SeedVR2 RGB at final save and byte-identical cache restoration. `860FACF6`, `44000693`, `D6A0610C` used processed Separate Alpha. `738EF538`, `739D6DE4`, `EA06F783`, `9CBFBA54` used original continuous opacity attached after SeedVR2 RGB. No source or game-output files were written. Output sizes were native 4x (64×64, 64×128 or 128×128).

Report and source/result contact sheet: `validation/local-only/conker-fruitful/991edea6fe2d4898bb7f9b022052d929/`. Visual inspection confirms SeedVR2 ran and sharpened these cases, but generated highlights/structure can change, especially the wood-like texture; this is not quality approval for game replacement.

**Restart the updated application**, select Fruitful Seed, then **Recreate selected textures** for old outputs. Cache identities changed with the corrected routing, so new processing does not reuse the old CPU-only results. Existing-output/processed-log skip policies still intentionally apply during ordinary watching; merely switching the profile does not recreate existing outputs. No global cache deletion is required.

## Repeat checks

```powershell
py -3 -m unittest discover -s tests -v
py -3 tools/test_fruitful_integration.py --source 'ORIGINAL_DUMP.png' --reference 'PROVEN_SEEDVR2_SEPARATE_ALPHA_4X.png'
py -3 tools/test_conker_fruitful.py
```

The live integration test requires an idle local ComfyUI. It isolates application data and output under this workspace's `validation/local-only/fruitful-integration/`; it never writes the game's Load directory. A source checkout needs Python and Pillow (`requirements.txt`). The launcher uses the available bundled Codex Python here, falling back to `py -3` elsewhere. Restart an already running older Faithful Remaster to load this build.
