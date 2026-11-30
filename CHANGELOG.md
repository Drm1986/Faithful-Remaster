## Unreleased — custom size routing and original alpha

- Fix Clean Heart antialiased cutouts being mistaken for protected effects and silently bypassing learned RGB recovery. Preserve original alpha and genuine effect/continuous-opacity protection; share the corrected classification with Compare modes and retain external-backend behavior. Both supplied tiny Conker examples completed real Clean Heart x8 SR with exact alpha and identical cache replay; game files unchanged. See docs/CLEAN_ANTIALIAS_RECOVERY.md.

- Add **6x / 8x** output choices for all three workflows, including Fruitful: native 4x inference followed by learned SR and final sizing to exact original-source multiples. Preserve original alpha, protected stencil/effect handling and fail-closed memory/detail checks; reject unsupported external backends. Real Fruitful ComfyUI runs produced 192x384 and 256x512 from 32x64, with exact alpha and identical cache replays. See docs/OUTPUT_SCALES.md.

- Reject known oversized direct SR-to-GLSL stages before uploading (4096 per side / 16MP cap). Exact reported failure: a 2048x2048 Comfy input, whose original dump is 32x32, was re-upscaled to 8192x8192 and failed host RAM allocation.
- Refuse the separate silent Lanczos-success fallback when requested extra learned SR fails or exceeds budget. Preserve the prior replacement, retain intentional protected-effect resizing, and version the production SR policy in cache identity. See docs/CLEAN_HEART_MEMORY_FAILURE.md.

- Add opt-in **Custom routing** directly under the three Main workflow cards in Profiles: select any main/fallback pair and a source-short-side threshold. Exact threshold uses Main; explicit texture overrides win. Persist per profile and show the effective mode in Texture Manager/Worker logs; no Material Lab step.
- Preserve original opacity in all production/Compare profiles, including Fruitful and white stencils. Run Fruitful native RGB without learned opacity for normal textures; version alpha cache policy and reject stale processed masks. Keep effect/strip/detail guards and let explicit size routing run before the generic tiny-size skip.
- 163 automated tests pass. Real ComfyUI validation: five fresh isolated Worker results and five identical cache restorations, all original-alpha exact; source/game files unchanged. See docs/CUSTOM_SIZE_ROUTING.md for controls, tests and current limits.

### Earlier additions in this development build

- Add **Blend Fruitful material** to Material Synthesis Lab: native Fruitful RGB supplies bounded fine luminance detail over a regenerated Strong base, using the same original, seed and native 4x dimensions. Balanced is the default transfer strength. Existing profiles, live routing and Separate Alpha are unchanged.
- Compare the actual current replacement, raw donor and blended candidate. Select the blend initially; raw donor cannot Apply. Enforce original-detail consistency and exact replacement boundaries alongside the existing Quality Gate, freshness, review and backup checks.
- 157 automated tests pass. Two real ComfyUI jobs completed on the supplied Conker wood/metal texture with original/game hashes unchanged. The blend improved measured detail relative to regenerated Strong but lost detail against the existing Fruitful-like game output; Apply correctly remained blocked. Gameplay/VR validation is outstanding. See docs/FRUITFUL_MATERIAL_BLEND.md.

- Add **Compare Strong detail (preview)** to Material Synthesis Lab: current replacement, regenerated Strong and tone-only Strong, with the two generated routes using the same original and seed at native 4x.
- Keep experimental Apply fail-closed even after review or passing measurements. Keep Restore/Enhance, Balanced defaults, existing profiles and live routing unchanged.
- Validate 17 originals through the real Worker in both modes, with isolated caches: seven full opaque routes use the experimental graph; ten protected routes remain pixel-identical. All 34 outputs preserve alpha and replay identically from cache. Originals and game outputs remain unchanged.
- Add display-only **Repeat 2x2 (tiles)** to all Lab comparison columns, with native-pixel join centering, bounded fit rendering and an oversized-repeat guard. View changes clear review without regenerating or modifying evidence.
- 151 automated tests pass, including real Tk lifecycle/render tests with mocked inference, repeat-pixel preservation and guard behavior. The comparison backend also passed a real ComfyUI test. See docs/STRONG_DETAIL_IN_APP.md and docs/TILE_REPEAT_PREVIEW.md for use and limits.

## 11.10.88-dev — Strong Believer clarity and small-texture recovery

- Preserve native Strong Believer hybrid detail in the final shader, using bounded low-frequency SDXL guidance and local luma contrast. Clamp to the native 3×3 color range and retain native outer-band pixels; keep checkpoint, seed, sampling, ControlNet and hybrid merge parameters.
- Route Strong Believer originals with short side 8–31 texels through native UltraSharpV2 SR without a VAE roundtrip. Thin-texture recovery keeps Strong's UltraSharp model, with source alpha and detail checks.
- Allow native RGB SR on continuous/antialiased alpha, preserving source opacity; enable the existing verified white-stencil Separate Alpha route for suitable logos. Keep explicit Effect / Glow and neutral radial-light protection, plus legacy external-backend behavior.
- Enforce source-detail/opacity/cache contracts in production and Compare modes. Preserve the prior API/UI under workflows/baselines; flatten updated native UI nodes so final-detail and hybrid shaders are independent. Version cache identities.
- 124 tests pass. Final real-worker validation: ten Conker originals, one job each, valid alpha and byte-identical cache restoration; sources and game outputs unchanged. Opaque changes are modest; no gameplay/temporal validation. See docs/STRONG_BELIEVER_CLARITY.md.

## Standalone Retro Recovery workflow comparison

- Add native 4x UltraSharpV2 Faithful / RealESRGAN Clean ComfyUI previews, each with explicit cutout or continuous source-alpha variants. Add no diffusion pass, new model download or automatic game replacement.
- Complete 30 real jobs on ten Conker originals, with controlled dimensions and source alpha. UltraSharpV2 had lowest source-grid visible RGB deviation across this sample; that is a consistency measure, not universal aesthetic superiority.
- Execute native cutout/continuous graphs separately: RGB exact against raw model output, binary alpha exact and continuous alpha within 2/255 of the Pillow reference. Add five workflow regression tests. Live app profile registration is not included in this standalone study. See docs/RETRO_RECOVERY_COMPARISON.md.

## 11.10.87-dev — Fix Texture Manager refresh jumps and repeated work

- Replace destructive, chunked list rebuilds with an atomic Listbox model update; unchanged lists are not rewritten. Preserve selected paths, multi-selection, active/anchor paths and vertical/horizontal viewports; never select the first texture after a selection disappears.
- Coalesce manual/automatic scan requests to one scan plus one pending request; cancel obsolete profile scans and discard their results. Clear obsolete profile views before accepting new actions.
- Deduplicate preview loads by source/output file stamps; permit one decoder and one latest pending selection. Invalidate stale previews when clearing the view. Debounce search, skip unnecessary per-path override resolution and remove synchronous full GC from scan completion.
- 105 automated tests pass, including real Tk list/preview concurrency and 10,000-row cases. Read-only Conker scan: 1,927 originals, stable selection/viewport across 30 updates, median 22.003 ms in the minimal manager harness. Full application GPU load and visual-filter performance were not benchmarked. No AI pipeline/cache version change or game-file writes.

## 11.10.86-dev — Preserve white logo lettering

- Detect opacity-defined white stencils in Fruitful Seed using source pixel contracts, excluding colored/shaded surfaces, protected effects and ambiguous binary encodings.
- Run the existing Separate Alpha branch only, then reconstruct white RGB with the original premultiplied/straight convention. No font, new symbol or OCR is introduced; normal Fruitful workflows remain available for other textures.
- Share production/Compare routing and enforce the white stencil RGB/alpha contract on cached images. Version cache identities.
- Actual Nintendo logo test: registered R visible, alpha identical to prior Separate Alpha output, no diffusion sampler, cache byte-identical. Source/game files unchanged; gameplay remains untested. See docs/WHITE_LOGO_RECOVERY.md.

## 11.10.85-dev — Recover thin textures without erasing source detail

- Route Fruitful thin textures with short side <16 texels and aspect >=2:1 through RealESRGAN 4x, retaining source alpha and mapping. This catches 32×12 grass missed by the existing 20:1 N64 strip threshold; it also applies outside RMG.
- Add a source-resolution RGB detail floor, excluding transparent RGB, before commit and cache restoration. Thin recovery checks local regions; ordinary Fruitful processing rejects catastrophic global detail loss. Failed ordinary candidates keep existing output.
- When model SR erases tiny-strip detail, use exact source-texel recovery rather than a smoothed image. Share production/Compare policies and version cache identities. Keep the previously fixed soft-icon route.
- Actual Conker grass: old Seed output rejected, RealESRGAN candidate passed every strict region, source alpha exact, cache byte-identical. No game output changed. 80 automated tests pass. See docs/THIN_TEXTURE_RECOVERY.md.

## 11.10.84-dev — Fix Fruitful skipping soft-alpha textures

- Separate RGB processing eligibility from the alpha branch. Soft alpha alone no longer bypasses SeedVR2 in Fruitful Seed.
- Use the existing Separate Alpha branch for confident cutout edges; preserve original continuous/uncertain opacity after native SeedVR2 RGB. Add no RGB filter, contour pass or model change.
- Share routing between production and Compare modes; version cache fingerprints. Keep manual/glow protection and other profiles' opacity rules.
- Seven real Conker cases completed AI + cache restoration tests; source and game-output paths unchanged. Existing outputs require explicit Recreate after restarting the updated build. See docs/FRUITFUL_SEED.md.
- 70 automated tests pass, including the existing Material Lab Quality Gate and new soft-alpha production/preview/cache checks.

## 11.10.83-dev — Fruitful Seed integration

- Add Fruitful Seed as the third selectable game/per-texture profile, with native SeedVR2 + the existing Separate Alpha branch; no contour additions or extra SR. Native 4x resolution is enforced.
- Retain processed cutout alpha at final save, preview and cache restore; reject invalid masks while preserving existing output. Keep existing source-alpha/effect protection in other routes.
- Extend Compare modes to Original + all three profiles. Back up migrated workflow-profile settings and retain custom entries.
- Real Mario production-worker output matched the standalone RGB/alpha exactly; cached restore was byte-identical. 64 automated regressions pass. No game output was replaced; gameplay tile quality remains unverified. See docs/FRUITFUL_SEED.md.

## Standalone SeedVR2 + existing Separate Alpha experiment

- Follow the requested old RGB/alpha arrangement: unchanged native SeedVR2 appearance plus the existing UltraSharpV2 Alpha API, attached after processing.
- Provide full and alpha-only attachment graphs, without contour filters, level adjustment, reference transfer or source-alpha fallback.
- Both API paths completed on the supplied Mario star and yielded identical final RGBA. RGB remains exact and the attached alpha exactly matches the actual Alpha workflow output. No game file was replaced.
- Add four regressions; 54 tests pass. See docs/SEEDVR2_SEPARATE_ALPHA.md for silhouette drift and limits.

## Standalone SeedVR2 UI contour experiment

- Add a source-alpha silhouette cleanup profile for binary-alpha UI/cutout assets, separate from outer-frame seam protection.
- Preserve SeedVR2 RGB away from a narrow rim; filter only that rim and replace Lanczos alpha ringing with a calibrated, source-derived smooth contour.
- Execute postprocess-only and integrated full SeedVR2 graphs on the supplied Mario 64 star. Numeral 3 and protected RGB stay exact; faint-alpha count falls from 813 to 87. Do not apply this profile to soft effects.
- Add seven regressions (50 total passing), native UI/API exports and measured contour/coverage limits. No game texture was overwritten. See docs/SEEDVR2_UI_CONTOUR.md.

## Standalone SeedVR2 edge-guard experiment

- Add native opposite-side wrap context with exact post-inference crop for known repeating textures.
- Add a 16px baseline border guard, 32px feather and optional white=protect UV mask, without installing custom nodes.
- Execute real stone border, periodic synthetic repeat and synthetic UV-mask tests through ComfyUI. Protected edge pixels match baseline exactly; distant mip and interior-quality limits remain explicit.
- Retain Quality Gate rejection for the real stone candidate. Add editable API/UI exports, 3x3 inspection reports and eight new regressions; 43 tests pass. See docs/SEEDVR2_EDGE_GUARD.md.

## 11.10.82-dev - source opacity, RGB effect protection and separate material graphs

- Preserve original alpha after final sizing; remove learned alpha from production and mode comparison. Protect continuous-alpha textures and smooth radial luminance glows from diffusion; keep raw color and opacity conventions intact.
- Reproduce and fix the supplied GPTE41 candle light map through the real Worker into an isolated Load folder. Its alpha was already opaque; RGB generation had turned a smooth light into a textured disk.
- Use RGB SR only for binary cutouts; keep Clean Heart / Strong Believer unchanged for ordinary opaque textures. Retire global material overrides in live recovery and default to workflow-native size; larger targets are explicit.
- Add dual-input material graphs with original-dump structural guidance, model-specific sampling and tiled VAE; export API/UI variants for installed Lightning and optional SDXL Base. Material changes remain reviewed and Quality Gate cannot be bypassed.
- Remove obsolete alpha/boost/lock/edge settings from the active UI and persisted records; back up config/profile files before their first version-specific write.
- Fix colliding ComfyUI upload names, validate cache before replacement, preserve known output on invalid cache/backend failure, and reject dumps changed during inference. Refuse unsafe legacy fallback if the processing layer cannot load.
- Add production-worker regressions and a clean source package. Actual results and remaining constraints: docs/CORE_REVIEW_11.10.82.md.

## 11.10.81-dev - Restore from Original Dump / controlled 3-way comparison

- Add independent Restore and Enhance backend passes beside an immutable baseline; share source/material reference snapshots, seed and comparison resolution. Balanced reconstruction and reference influence defaults.
- Add three real preview panels, candidate selection, raw diagnostics and synchronized native-comparison-pixel inspection.
- Remove the quality-warning override. Reject global/local detail regression, increased original-dump drift, stale or missing evidence, changed files and reduced native resolution; require visual improvement review.
- Retain the 1024px safety cap; larger baselines are preview-only. Preserve mapped output names, source dumps, backups and atomic Apply.
- Add automated backend/commit regressions, real Tk lifecycle checks and an opt-in local ComfyUI smoke-test script. See docs/RESTORE_COMPARISON.md and docs/RESTORE_TEST_RESULTS.md for results and remaining limits.

## v11.10.80 — Material Synthesis V2, selective recovery and non-destructive quality gate
- New locally composited V2 preview: preserve existing high-detail regions, game-defined edges, opaque alpha and texture matte; target only weak surface areas.
- Always produce a separate raw candidate for diagnostic comparison without applying it.
- Conservative quality heuristics report fine-detail gain, structure/color drift, adjusted area, and whether to keep baseline; warn and lock Apply until manual override for risky results.
- Prevent applying stale previews if the underlying replacement has changed during processing.
- Warn prominently when applying Lab preview would reduce output resolution.
- No changes to normal preset workflows, game profile configs, automated quarantine, ComfyUI models or watched texture processing.
- Requires visual/on-device verification: automated metrics cannot identify true versus hallucinated material detail.

## v11.10.79 — Material Synthesis Lab reference influence

- Reference influence is now independently adjustable: Off, Gentle, Balanced (default), Strong.
- Reference texture transfer targets micro-grain only; high-confidence image boundaries, tile edges, near-white/black mattes and alpha are protected.
- Two-stage controlled integration (before SDXL + subtle after SDXL) makes strength differences more observable.
- Live Logs report effective reference gains and RGB changes in each stage.
- Changing Lab settings invalidates the previous preview until regenerated; original and emulator replacement untouched without Apply.
- No external model changes; same ComfyUI workflow. Not benchmarked on an actual RTX 5080 / ComfyUI machine.

## v11.10.78
- Added opt-in Material Synthesis Lab for clean, material-aware detail restoration with three preview strengths, optional surface reference, and explicit backed-up Apply action. Default detail output is about 1K, not forced 4K.

## v11.10.78
- Added opt-in Material Synthesis Lab for clean, material-aware detail restoration with three preview strengths, optional surface reference, and explicit backed-up Apply action. Default detail output is about 1K, not forced 4K.

## v11.10.77 — Edge-guided material detail and A/B comparison

- Optional **Edge Guide** for Stone, Plaster / Wall, Wood, Metal, Fabric and Ground / Sand: preserves contours from the real source near original edges while retaining generated texture grain away from those edges. The correction runs before optional learned 4K Super Resolution.
- Edge Guide does not classify textures automatically; it skips UI, mixed atlases, skin, nonopaque alpha/glyphs, grayscale and palette/mask inputs. Default OFF per game; low-frequency Structure Lock is now OFF by default for new profiles (existing saved choices are honored).
- Both standard and universal worker paths use Edge Guide, with an explicit applied/skipped diagnostic and measurable RGB delta. Cache identities include the option to avoid stale restoration.
- **Texture Manager > Right-click > Save current output as A/B baseline**, then **Compare A/B baseline vs current** opens a swipe viewer. The baseline is stored separately per game/profile and does not touch current outputs or emulator dump files. No automatic snapshots or mass copies.
- No extra Python dependencies, ComfyUI nodes or models required. Existing material recovery and 4K paths stay intact.
- Tested: synthetic displaced-contour preservation, alpha/UI protections, GUI initialization, and live A/B viewer on test files. Real RTX 5080/ComfyUI image quality and in-game behavior require user validation.

## v11.10.76 — Structure Lock opaque RGBA fix

- Structure Lock now accepts fully opaque RGBA and preserves its alpha channel while adjusting RGB.
- Non-opaque alpha, masks, UI and atlases still protected.
- Measured delta and clear skip explanations in Live Logs.

## v11.10.75 — Material-Aware Structure Lock
- Per-material SDXL tuning, optional UV/color structure lock, protected UI/alpha/masks, profiled cache and diagnostics.

## v11.10.74
- Explicit per-texture 4K target, output resolution preflight, learned-vs-Lanczos diagnostics, and policy-separated cache.

## v11.10.73 — Real universal workflow material/detail fix

- Fixed a runtime override in `faithful_universal.py` that prevented Material Rich and Aggressive Reconstruction from reaching the actual ComfyUI API workflow. Optional 2K/4K SR now follows the same processing route.
- Force Recreate skips cache and preserves previous replacement outputs until valid new outputs are successfully saved.
- Per-texture detail overrides are passed into selected-only jobs explicitly; diagnostic logs show effective style, actual sampler settings and output location.
- Enabled core Create Rules/tiny guards in the universal worker, respecting OFF-by-default legacy settings.

## v11.10.72 — Instant selected-only recreation

- Texture Manager > Recreate Selected, Recreate with Mode, and per-texture 2K/4K/Material Rich actions immediately start a selected-only background ComfyUI job when watching is stopped. **Start Watching is no longer required.**
- Selected-only mode processes only the chosen textures; it skips full Dump scanning, the normal game backlog, missing-output scans and all watch-session startup scans.
- If the watcher is already running, selected textures use MANAGER priority, ahead of HIGH and LOW (after the active ComfyUI job).
- Selected-only jobs can be cancelled with Stop and **never** trigger the Shutdown PC when current project finishes setting.
- The game profile cannot be switched while a selected-only job is running. Further recreate requests are blocked until it finishes to prevent deleting an output in use.
- ComfyUI is auto-started when enabled; if it remains offline, the selected-only job reports a clear error instead of waiting forever.
- Original dumped textures are never deleted; replacing a selected output still clears the prior output and relevant hash-cache entries after the user's confirmation.
- GUI startup test, worker selected-only isolation tests, and manager queue-priority tests passed. Real RTX/ComfyUI processing remains untested in this environment.

## v11.10.71 — Material Detail Recovery

- Opt-in SDXL material detail presets, per-game settings, and per-texture material tagging via Texture Manager.
- Protected UI and mixed atlases, reduced new-profile 4K source threshold to 128px, and preserved unchanged Faithful cache compatibility.
- See RELEASE_NOTES_v11.10.71.md for workflow tuning and test guidance.

## v11.10.69 — Startup crash hotfix
- Fix Dashboard initialization crash caused by missing `free_comfy_memory_var` in V11App.
- Preserve v11.10.68 resource optimizations.

## v11.10.68

- Optimized watcher queues and initial indexing for huge dump folders.
- Reduced repeated queue-stat disk checks during watching.
- Stopped loading cache_index.json during normal processing unless metadata saving is enabled.
- Added tiny texture guard before ComfyUI to skip 1px/8px strips safely.

# Changelog

## 11.10.95

- Include required SSL runtime support data in frozen Windows releases; fix false
  Offline/Errno 2 and unnecessary backend restart attempts without weakening TLS.
- Extend frozen checks to TLS context creation and optional real ComfyUI image
  roundtrip; correct outdated transparency guidance in Settings.

## 11.10.94

- Fix general white-stencil processing: retain processed Separate Alpha in production,
  Compare and final RGBA composition; preserve straight/premultiplied RGB conventions.
- Recover Clean Heart RGB for nonuniform-color continuous-alpha textures while
  preserving source opacity. Keep explicit/detected and flat-color effects protected.
- Version the shared alpha/stencil cache policies. Validate with arbitrary synthetic
  inputs plus the exact reported assets, real 4x/8x jobs and cache replay.

## 11.10.93

- Replace the Python-dependent release launcher with a complete standalone Windows
  bundle containing Python, Tcl/Tk, Pillow and application modules.
- Add a reproducible PyInstaller build and frozen GUI startup check. Windows ZIP
  launchers/shortcuts use the bundled executable; source requirements stay separate.

## 11.10.92

- Integrate the new transparent texture-restoration icon into all app PNG/ICO
  assets, the native Windows launcher resource and shortcut defaults.
- Display the same branding on the GitHub README and distribute a refreshed
  Windows package. Texture processing behavior is unchanged from 11.10.91.

## 11.10.91

- Enable the existing Separate Alpha workflow for Clean Heart and Strong Believer
  cutouts in production and Texture Manager Compare. Attach it to the existing
  RGB recovery path without changing its model/settings; preserve the processed
  mask through final sizing and source-detail recovery.
- Include the alpha graph SHA256 in the route/cache identity. Old original-mask
  previews regenerate automatically. Effects, continuous opacity, protected
  lettering/thin textures and external backends retain their existing safeguards.
- Actual supplied CONKER BFD#71E72D4C#0#2_all.png: both modes produced 128x220 at
  4x and 256x440 at 8x with processed masks, valid comparison previews and exact
  cache replays. Source/game files unchanged. See docs/SHARED_SEPARATE_ALPHA.md.

## 11.10.90-dev

- Connect Fruitful Seed cutouts to the existing Separate Alpha workflow verbatim
  (4x-UltraSharpV2), then attach its opacity to zero-noise SeedVR2 RGB. Retain the
  processed mask through final sizing, saving, Compare and cache restoration.
- Keep continuous-opacity/glow effects and protected lettering/thin-texture routes
  on their original source contracts. Reject flat/inverted/unrelated processed masks
  before replacing an existing output. Changed API content invalidates older caches.
- Real private-cutout Worker tests at 4x (128x256) and 8x (256x512) retained processed
  alpha distinct from source resizing, with byte-identical cache replays and valid
  comparison previews. All 186 automated tests passed. See docs/FRUITFUL_ZERO_NOISE.md.

## 11.10.89-dev

- Replace bundled Fruitful Seed RGB inference with official SeedVR2 3B FP8,
  input/latent noise both zero, seed 42 and automatic source-relative 4x.
- Support existing Auto/native, 6x, 8x, 2K and 4K resolution policies for Fruitful.
  Larger outputs use the existing learned SR/final sizing stage, including its
  source-size gate, memory budget and refusal of resize-only fallbacks.
- Keep original opacity at final output size, protected effects/lettering,
  Custom routing and independent Texture Manager comparison. Decouple protected
  white stencils from the RGB graph; update the Lab donor seed binding.
- API graph fingerprints invalidate old Fruitful preview/output caches without
  deleting user files. Preserve previous game outputs until a successful save.
- Validation: 184 automated tests passed; six real isolated Worker results and
  six byte-identical cache replays passed, plus production comparison. See
  docs/FRUITFUL_ZERO_NOISE.md for setup, evidence and visual limitations.

## v11.10.67

- Memory/VRAM optimization build.
- ComfyUI models are unloaded when the queue is idle.
- Texture Manager no longer rescans in the background while hidden.
- Live watcher streams new-file discovery to reduce RAM churn.

# Faithful Remaster v11.10.66

- Strengthened Close ComfyUI for portable ComfyUI processes that remain alive after their launcher closes.
- Always attempts port-based shutdown on the configured local ComfyUI URL after root-path cleanup.
- Uses direct netstat/taskkill fallback with better PID logging.

# Changelog

## v11.10.65

- Fixed broken launcher scripts from v11.10.64.
- Added robust visible and hidden Python launcher fallbacks.
- Added debug console launcher.

# Faithful Remaster v11.10.64

- Fixed launcher version text and Python detection fallback.

# Changelog

## v11.10.63

- Improved Close ComfyUI reliability for portable `.bat` launchers.
- Added fallback close by configured local ComfyUI port.
- App exit now uses robust ComfyUI close path when enabled.

# v11.10.62

- Added Close ComfyUI button in Dashboard and Settings.
- Faithful Remaster now closes ComfyUI process trees it launched when the app exits.
- Manual Close ComfyUI can close the configured ComfyUI root after confirmation.
- App exit is treated as manual stop and will not trigger shutdown-PC automation.

## v11.10.61

- Added Create Rules Resolution mode: Any or Custom.

# Faithful Remaster Changelog

## v11.10.60

- Added Custom Rule Type: Any, Sparse alpha, Cinematic EFB.
- Removed mandatory bundled Universal sparse-alpha rule seeding.
- Kept custom rules game-specific by default, with Universal optional only by explicit user choice.
- Kept Color focused on Empty / Totally black / Totally white.

# Changelog

## v11.10.59

- Restored Create Rules handling for Dolphin XR / Super Mario Strikers 80x80 sparse alpha mask dumps.
- Added `Sparse alpha / tiny mask` Custom Rule color condition.
- Added built-in universal 80x80 sparse alpha quarantine rule, enabled by default and reversible.

# Faithful Remaster v11.10.58

- Workflow audit / safety hotfix for Create Rules.
- Included / protect rules now take priority over quarantine/exclusion rules.
- Startup Create Rules no longer quarantines protected matches.
- Legacy guard defaults are off by default but no longer reset every startup after manual Advanced / Legacy changes.


## Faithful Remaster v11.10.57

- Moved legacy/global dump protection and advanced cleanup controls into Settings > Advanced / Legacy.
- Legacy/global dump protection now defaults to OFF for all profiles and games.
- Added Dashboard option: Shutdown PC when current project finishes. Manual Stop Watching cancels shutdown.

# Faithful Remaster v11.10.55

- Fixed the Custom Rule resolution input color so text remains readable in the dark UI.
- Added a visible Dashboard Quick Settings toggle: Apply Create Rules on startup + watch.
- The toggle controls startup scan, live-watch checks, and the final guard before ComfyUI processing.

# Faithful Remaster v11.10.53

- Create Rules now supports per-rule modes: Warn only, Exclusion only, and Exclusion + quarantine.
- Added manual resolution rules for exact WIDTHxHEIGHT patterns, with optional filename suffixes.
- Live watcher applies Create Rules before HIGH priority queue and before ComfyUI.
- Broad EFB/cutscene auto-quarantine is now labeled as a legacy/global guard and defaults off for new profiles; game-specific Create Rules are preferred.

- Create Rules now apply live while watching, before newly dumped files enter HIGH priority.
- Added a final before-process Create Rules guard so approved auto-quarantine rules cannot be bypassed by queued files.
- Optimized live rule matching to test only newly discovered files using cached approved rules and safe-list metadata.

# Faithful Remaster v11.10.50

### Changed

- Renamed **Texture Manager > Unnecessary Dumps** to **Texture Manager > Create Rules**.
- Renamed the context menu action to **Add selected to Create Rule**.
- Updated labels to avoid implying that every rule target is always unnecessary; rules can also be used to catch mistaken/important pattern cases and mark them safe.

### Improved

- Create Rules quarantine now uses one stable per-game/profile quarantine area instead of creating a new timestamped folder for every quarantine action.
- Each Create Rules quarantine operation is tracked by a manifest `batch_id`, so **Restore Last Batch** still works without folder spam.
- Selecting **Filter > Quarantined** now forces a full quarantine refresh so the Texture Manager shows all quarantined files for the current game/profile, not only the last action.

### Safety

- Create Rules still uses reversible quarantine only.
- No permanent deletion is performed.
- Existing old quarantine session folders remain readable/restorable.

# Faithful Remaster v11.10.49

- Optimized live watcher scans for large active queues.
- Added fast filename-derived dimensions for Texture Manager and Dump Pattern Trainer.
- Added Active rule selector in Texture Manager > Unnecessary Dumps.
- Optimized unnecessary-rule matching with filename prefilters before image hashing.
- Added optional cleanup of Faithful Remaster ComfyUI temp outputs after successful save.
- Improved ComfyUI missing-upscaler error hints.

# Changelog

## Faithful Remaster v11.10.47

### Added

- Added **Texture Manager → Unnecessary Dumps** review area.
- Added **Dump Pattern Trainer** for game-specific unnecessary dump rules.
- Added Warn-only rules that can be approved for Auto quarantine after review.
- Added Dashboard warning for highly suspected unnecessary dump patterns.
- Added review actions: Show Matches, Quarantine Matches, Restore Last Batch, Mark Selected Safe, Disable Rule, and Delete Rule.

### Safety

- Unnecessary dump handling uses reversible quarantine only.
- No permanent delete is performed by this feature.
- Rule actions are profile/game-specific.

### Improved

- Kept automatic missing-output checks incremental to reduce watching slowdowns.
- Preserved v11.10.45 ComfyUI storage cleanup tools.

## Faithful Remaster v11.10.45

### Added

- Added a ComfyUI output/temp usage analyzer for Faithful Remaster generated copies.
- Added safe manual cleanup with exact file/size confirmation before deletion.
- Added optional automatic deletion of ComfyUI output copies after a replacement texture is saved successfully.
- Added shortcuts to open the configured ComfyUI output and temp folders.

### Fixed

- **Auto-fill Folders** now replaces existing Dump and Replacement locations when pressed instead of working only with empty fields.

### Safety

- Cleanup is restricted to Faithful Remaster-owned subfolders and Faithful-prefixed uploads.
- Emulator replacement textures and unrelated ComfyUI files are never included.

## Faithful Remaster v11.10.44

### Fixed

- Fixed the ComfyUI Start file selected in Settings > Workflows & Backends reverting to the previous path.
- The Backend Manager Browse action now saves the selected path immediately and synchronizes it with the active profile.

### Improved

- Replaced repeated full missing-output scans with an incremental, bounded check that reuses the live Dump index.
- Missing processed-log entries are now updated once per batch instead of rewriting the log once per missing texture.
- Manual **Check Missing Load** still performs an immediate complete check of the current live index.

## Faithful Remaster v11.10.43

This update focuses on safer cleanup, Azahar / 3DS framebuffer handling, Texture Manager batch behavior, and more reliable queue/output detection.

### Fixed

- Fixed black RGB textures with useful alpha data being mistaken for empty or blank dumps.
- Protected alpha-only glyphs, letters, masks, and overlays from safe blank cleanup.
- Fixed a case where real dumps with missing outputs could remain skipped after cleanup.
- Fixed Texture Manager mass mode changes affecting only the first selected item visually.
- Fixed stale queue behavior where already-existing outputs could still be sent to ComfyUI.
- Fixed `WindowsPath is not JSON serializable` after existing-output detection.
- Fixed N64 database source path and reduced legacy 404 noise.

### Improved

- Improved Azahar / 3DS padded framebuffer detection:
  - 512x256 dumps containing a 400x240 viewport;
  - white fade frames;
  - black fade frames;
  - dark transition frames;
  - washed-out fade frames.
- Added false-positive protection so colored padded texture atlases are preserved.
- Improved missing-output detection after quarantine / cleanup.
- Restored EFB / cutscene cleanup controls across profiles.
- Improved N64/RMG title detection using current No-Intro database paths and fuzzy folder-name matching.
- Added Texture Manager copy helpers:
  - copy texture filename;
  - copy original path;
  - copy output path;
  - copy all details.

### Notes

- Azahar / 3DS cleanup is now safer for Ocarina of Time 3D-style dumps.
- Alpha masks and glyph sheets should no longer be treated as blank files.
- Existing outputs should not be reprocessed unnecessarily.

## Faithful Remaster v11.10.42

- Missing Load Check now uses stricter output checks for the active profile.
- Processed entries with missing outputs can be requeued correctly.
- Sparse alpha / mask dumps are no longer hidden from missing-output checks merely because they are mask-like.

## Faithful Remaster v11.10.41

- Added false-positive protection for Azahar padded texture atlases.
- Colored/brown padded 512x256 artwork textures are preserved instead of being quarantined as framebuffers.

## Faithful Remaster v11.10.40

- Added broader Azahar padded framebuffer detection, even when the profile emulator value is generic or missing.
- Detected common `tex1_512x256_..._1_mip0.png` 3DS framebuffer patterns.

## Faithful Remaster v11.10.39

- Added Azahar fade-frame detection for white, black, dark, and low-variation transition buffers.

## Faithful Remaster v11.10.38

- Added Azahar padded 3DS framebuffer detection for 512x256 dumps containing a 400x240 viewport.

## Faithful Remaster v11.10.37

- Fixed mass changing texture modes in Texture Manager so multi-select changes refresh correctly.

## Faithful Remaster v11.10.36

- Restored EFB / cutscene cleanup settings visibility across all profiles.

## Faithful Remaster v11.10.35

- Fixed N64 database source path.
- Improved RMG / Project64 game-title detection.
- Added fuzzy N64 folder-title matching.

## Faithful Remaster v11.10.34

- Fixed `WindowsPath is not JSON serializable` crash.
- Added final existing-output guard before ComfyUI submission.
- Purged already-existing outputs from queues.

## Faithful Remaster v11.10.33

- Added Texture Manager copy helpers for filenames and paths.

## Faithful Remaster v11.10.32

- Improved existing-output detection when adopting existing Dolphin load packs.
- Updated N64 database path handling.

## Faithful Remaster v11.10.31

- Added DuckStation / FF8-friendly duplicate handling.
- Improved Texture Manager scanning and scrolling.
- Added Batch Queue Skip and Previous controls.
- Improved quarantine-based cleanup safety.

## v11.10.70
- Profile-based target output resolution: Auto / Keep current / 2K / 4K.
- Optional learned 4x ComfyUI super-resolution after RGB/alpha workflow when safely feasible.
- Per-texture 2K/4K recreate actions and persistent resolution overrides; user-selectable SR memory budget.
- Aspect/alpha preserved, memory-budgeted SR, explicit resize-only fallbacks, resolution-aware cache signature.
- Post-save ComfyUI output cleanup and correct output format conversion.
