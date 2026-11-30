> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Restore / Enhance comparison (11.10.81-dev)

Open Texture Manager, select one opaque surface dump and open **Material Synthesis Lab** from its context menu. An existing replacement is required for the baseline.

1. Use the same stone texture and browse to the same material reference as the previous experiment. The older Lab did not retain the reference path. For the current test, the user supplied `Pictures/Screenshots/Screenshot 2026-10-27 012152.png`; choose that image. New comparison reports record the reference path and hash.
2. Leave **Reconstruction Strength = Balanced**, **Reference Influence = Balanced**, **Material = Stone**, and **Seed = 42**. Generate the 3-way comparison.
3. Baseline shows current output at the comparison resolution. Restore feeds the original low-resolution dump into a separate SDXL pass; Enhance feeds the existing output. Both use the same workflow, reference snapshot, dimensions and seed. The raw proposals are selectively composited against the same baseline to protect existing geometry and detailed areas.
4. Inspect both results. Enable **100% comparison pixels**, then drag to pan all views together. Select a candidate and confirm visual improvement only when original style, fine details, carvings and mapping survive. Raw diagnostic proposals cannot be applied.
5. Apply becomes available only if measurements pass, the candidate retains native output dimensions, files are unchanged, processing is stopped, and visual review is confirmed. The final confirmation creates a unique backup before the mapped output is atomically replaced. There is no warning override.

Each run saves a `comparison.json` with source/reference/baseline and candidate hashes, graph hash, seed, dimensions, controls and measurements in the game's Lab folder. Inputs are snapshotted once; changing controls while a job runs discards that result from the UI. An incomplete pair never becomes applicable. Closing the dialog lets an already submitted inference finish without touching replacements.

## Limits

- The SDXL pass retains the existing 1024px/one-megapixel safety cap. A native 4K baseline gets a clearly labeled, controlled 1024 comparison. **Apply remains blocked even if working-resolution measurements pass.** The original 4K output stays intact. Full-resolution/tiled synthesis is not implemented here.
- Image measurements are conservative heuristics; added grain is not proof of recovered detail. Global and corresponding 64px tile detail, low-frequency drift, original-dump fidelity and safe coverage are checked. A passing score still requires visual review; original artistic identity cannot be proven automatically.
- Identical seed and graph improve control but do not guarantee bitwise reproducibility across model versions, GPU kernels or backend changes. Reference transfer uses the existing high-frequency conditioning rather than a new reference model.
- Grayscale, palette/mask, useful-alpha and tiny textures remain excluded. Existing replacement aspect and integer scale must match the dump. Atlas semantics cannot be inferred automatically; select only a known material surface.
- Normal processing, profiles, dump filenames and texture routes are inherited from v11.10.80. The currently installed application is separate from this working copy.

## Automated regression checks

From this project directory with Python 3 and Pillow installed:

```powershell
py -3 -m unittest discover -s tests -v
py -3 -m py_compile material_synthesis_lab.py material_synthesis_v2.py material_comparison.py material_lab_ui.py
```

The unit tests use synthetic images and a substitute inference runner. Tk tests create real windows and require a desktop session. They cover independent route inputs, matching controls, exact border pixels, blur/identity rejection, alpha/dimension failures, file tampering, the negative-detail case, preview-only 4K safeguards, backup freshness, successful guarded commit, UI defaults, stale settings and closing during generation. A passing commit fixture tests the commit guard, not perceptual quality.

Optional live test, with ComfyUI already running and idle (submits two real jobs, never applies):

```powershell
py -3 tools/test_live_material_comparison.py --source 'PATH_TO_ORIGINAL_DUMP.png' --baseline 'PATH_TO_CURRENT_OUTPUT.png' --reference 'PATH_TO_SAME_STONE_REFERENCE.png' --seed 42
```

The live script isolates application settings and saves local comparison artifacts under `validation/local-only`. These may contain user textures and must not be redistributed. It does not start or stop ComfyUI. Compare the recorded reference hash when repeating a reference-assisted experiment. Test in-game only after native-resolution candidates pass both numerical and visual checks.

## Source provenance

The selected workspace was empty and contained no Git repository. The existing Python project was copied from the locally supplied **Faithful-Remaster-v11.10.80-Windows / Faithful Remaster v11.10.80 Windows** package in Downloads, excluding bytecode caches. No remote, upstream branch or original Git history was available. Only the Lab modules, documentation, version marker and added regression/live-test files were changed. Installed packages, game dumps and emulator replacements were not edited by development.
