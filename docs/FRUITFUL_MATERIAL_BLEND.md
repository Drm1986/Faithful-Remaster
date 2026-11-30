> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Fruitful material blend in Material Synthesis Lab

For direct live workflow selection without the Lab, use [Custom size routing](CUSTOM_SIZE_ROUTING.md). That later feature also supersedes the earlier processed-alpha policy with original alpha in all production workflows.

Restart Faithful Remaster from the project launcher. Select a processed opaque surface in Texture Manager, open Material Synthesis Lab, then choose **Blend Fruitful material**. Reconstruction Strength starts at Balanced and controls only the bounded detail transfer. Seed defaults to 42. Reference Influence, reference image, material selector and Lab model selection belong to the separate Restore/Enhance feature; this button does not use them.

The columns show the current replacement, a native Fruitful Seed donor and a Strong + Fruitful candidate. The candidate is selected automatically. The Raw view shows regenerated Strong on the right, for comparison with the blend. Use 100% comparison and Repeat 2x2 for border review; confirm visual review only after inspecting the actual candidate.

Both models run on the same original dump, seed and native 4x dimensions. Their different models do not produce equivalent noise merely because their seed numbers match. Native Fruitful RGB inference is unchanged. A separate CPU stage adds bounded donor luminance detail over Strong RGB, masked away from detected source/base edges, black/white regions and the outer rim. It does not transplant donor colors or the whole donor shape. This is a conservative heuristic, not a guarantee of semantic or UV correctness.

The branch currently accepts opaque surfaces with original short side at least 32, with at most 1024 pixels per generated side and the Lab pixel cap. Meaningful alpha, glow, tiny textures and palette masks stay on their existing protected production routes. Existing Fruitful, Strong, Clean Heart and Separate Alpha workflows and live routing are unchanged. This is an opt-in Lab comparison, not a new automatic live profile.

Only the blend can be applied. The raw donor is diagnostic. Apply requires matching native dimensions, unchanged source/baseline/candidate hashes, original-detail consistency, unchanged replacement boundary, measurable detail gain, no detected local detail loss or excessive large-scale/color change, and visual confirmation at 100%. A passing measurement does not prove better appearance. Apply backs up the previous output and rechecks freshness before atomic replacement. Quality Gate warnings keep Apply disabled.

## Actual validation, 2026-10-29

- `python -m unittest discover -s tests -q`: **157 tests passed**. Includes real Tk controls with mocked inference, both graphs sharing seed/resolution, bounded fine-detail transfer, zero-mask/input preservation, alpha/dimension/overwrite rejection, raw-donor exclusion and source-detail/boundary Apply blockers.
- Two real ComfyUI jobs on the supplied `CONKER BFD#657D83B7#2#1#ED0C9DDA_ciByRGBA.png`, seed 42, Balanced, 32x64 original to 128x256. Both jobs completed; original dump and current game replacement hashes remained unchanged. No Apply was performed.
- The current game output already resembles native Fruitful. The hybrid did **not** beat it: fine-detail energy delta -1.354, worst local loss 2.293, low-frequency shift 4.517 and changed boundary. Quality Gate correctly rejected Apply. Visually the blend remains closer to Strong, with less aggressive material richness than raw Fruitful.
- This does not mean no detail transferred: relative to the regenerated Strong base only, the same blend measured +0.450 detail energy, no detected local loss, 0.433 low-frequency shift and identical outer boundary. That auxiliary diagnostic is not the Apply baseline and does not override rejection against the actual game replacement.
- Local evidence: `validation/local-only/fruitful-hybrid/2c9fff2368394f33b9e067640947a072/live_report.json` and `comparison_sheet.png`. These are machine-specific validation artifacts, excluded from packages. Gameplay, VR appearance and temporal stability remain untested; no universal improvement is claimed.

To repeat the real test while local ComfyUI is idle on port 8188, run `python validation/run_fruitful_hybrid.py`. It reads the exact supplied Conker dump/current output, writes isolated previews, checks hashes and records blockers. It never calls Apply. Paths in that script are specific to this machine; automated regression tests do not require ComfyUI or game files.
