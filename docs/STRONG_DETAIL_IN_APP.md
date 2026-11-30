> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Strong detail comparison inside Faithful Remaster

## Use

1. Reopen Faithful Remaster from this project after updating source files.
2. In Texture Manager, select one processed **opaque material** with an existing
   replacement. Open **Review selected texture in Material Lab**, or the matching
   Material Synthesis Lab context-menu entry.
3. Press **Compare Strong detail (preview)**.
4. Compare the current output, regenerated current Strong and tone-only Strong.
   Enable **100% comparison pixels** and drag to pan all three views together.
   For materials intended to repeat, enable **Repeat 2x2 (tiles)** to inspect
   their joins. This is display-only; it never changes saved texture dimensions.

The two generated columns use the same original and seed. The left column is the
existing replacement and may have been produced by another profile/seed. Its
comparison copy is resized to the same native Strong 4x canvas; dimensions are
shown explicitly. A different native size is never silently treated as equivalent.

This mode uses the current Strong workflow/models. Reconstruction strength,
reference influence, material, reference image and Lab model choices apply to
Restore/Enhance, not to this diagnostic mode. The seed entry is used. Original
Restore/Enhance behavior and Balanced defaults remain unchanged.

**Apply always remains disabled for this experimental comparison**, even after
visual-review confirmation and passing metrics. No live profile was replaced.
The mode is limited to opaque originals whose 4x result fits within 1024x1024.
Transparent sprites, glows and special alpha encodings remain on existing routes.

## Implementation and verification

- Added `material_comparison.compare_strong` with immutable input snapshots,
  identical seed/graph controls, validated output dimensions, source-detail and
  local-detail diagnostics. Actual generated outputs are displayed directly;
  they are not silently selectively blended after inference.
- Added a single preview action to the existing three-panel Lab. Settings changes
  invalidate results; the shared job lock prevents concurrent internal Lab jobs.
  Inference stays off the Tk thread. Existing Apply freshness and backup guards
  still apply to normal Restore/Enhance results.
- Experimental Apply is blocked by both mode identity and metadata, independently
  of the measured scores. Tests confirm that even deliberately passing scores,
  review confirmation and clearing one experimental flag cannot commit the result.
- **151 automated tests passed**, including six real Tk tests with inference
  mocked. UI generation, mode display, disabled Apply and window lifecycle ran
  through actual widgets. Repeat mode also checks actual pixel scale, review
  reset, unchanged evidence and visible memory-limit feedback after panning.
- A real ComfyUI call through the new comparison backend generated both routes
  and confirmed Apply stays blocked after review. The user's running app process
  was not restarted or directly operated; reopen it to load these source changes.

## Expanded real-Worker test

Seventeen original textures were processed twice in isolated output directories:
Conker lettering, logo, thin grass, coin, eye, wood, stone, water, character atlas,
soft-alpha assets and flame, plus GPTE41 stone, character atlas and candle halo.

- 34 actual Worker outputs, plus 34 cache-restoration checks, completed without errors.
- Seven full opaque routes actually submitted the changed merge graph.
- Ten protected routes bypassed the change and remained pixel-identical to baseline.
- All 34 outputs passed their applicable source/stencil/processed-alpha contract.
- All 34 cache restores reproduced the original output bytes exactly.
- Original file hashes stayed unchanged; no emulator replacement folder was written.
- Strict source-detail issues remain, including the stone. No VR movement,
  seam/UV rendering test or universal visual superiority was established.

The first batch `e904dd06ec9148eba26f3640947cbd91` is **not evidence of experimental
inference**: it reused baseline cache entries because Worker cache paths are
process globals, not `cfg['profile_dir']`. It was discarded. The corrected test
uses distinct global cache/index paths for each mode and sample, and rejects an
unexpected first-pass cache hit. This changes only the isolated test process,
not the running app's cache or profile settings. Any future promotion of an
in-memory workflow override must also update its production cache identity.

## Evidence and repeat instructions

Corrected batch:
`validation/local-only/strong-tone-worker-batch/62daa1006a4340b0b3436332aa0d426d/report.json`

Real in-app comparison backend:
`validation/local-only/strong-lab-live/11bbe029f939439994098167345df10b/3ec15a5a0ce74396b839f69ab6f09187/comparison.json`

```powershell
python -m unittest discover -s tests
python tools/test_strong_tone_worker_batch.py
python tools/test_strong_lab_live.py
```

Live tests require the local original samples and idle ComfyUI on port 8188.
The last command intentionally uses the corrected batch's recorded baseline;
update its explicit reference if evaluating another baseline run.
