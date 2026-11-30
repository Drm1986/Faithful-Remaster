> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Rich Balanced comparison — 2026-10-28

## Change

Added experimental PBRify Rich Balanced 4x/8x API and UI graphs. Denoise is 0.16
instead of 0.24. The final RGB blend is 65% native PBRify upscale / 35% refinement.
Original alpha remains independent. Stable Faithful Remaster profiles are unchanged.

Load `workflows/experimental_rich_material/PBRify_Rich_Balanced_8x_UI.json` in
ComfyUI, choose an original opaque material and Run. The preview saves under
`output/Faithful_PREVIEW_ONLY/rich_balanced_8x`. Do not install it as an automatic
replacement profile. 4x is exported and schema/unit checked; the new live comparison
below used Balanced 8x only.

## Controlled live comparison

Three original GPTE41 dumps, four routes each: Strong Believer 4x, native PBRify
4x, Rich 8x and Balanced 8x. All diffusion routes used seed 531012038478315.
Previous manually generated Rich outputs had different seeds, so they were not
reused. PBRify 4x was also resized to 8x with Lanczos as a no-diffusion control.
Full images and the same normalized detail regions were displayed at equal sizes.
Different pipelines still do not share identical noise distributions.

Strict source-detail consistency floor (not a quality ranking):

| Source | Strong | PBRify | Rich | Balanced |
|---|---|---|---|---|
| `d4e4a7e271615f96`, stone 128x128 | reject | reject | reject | reject |
| `085073839a99b0d1`, character atlas 256x256 | pass | pass | pass | pass |
| `0e774ec824a632c6`, character atlas 256x256 | pass | pass | reject | pass |

Balanced reduced the large synthesized grain seen in Rich on stone and stayed
closer to native SR in the small ornaments. It did not restore all regular
chain-mail shapes: some changes already exist in native PBRify. Strong retains
more distinct elements in that region. Balanced is not a proven replacement
for Strong, and a passed floor is not evidence that it beats the baseline.

Balanced generation took 21.09 / 48.61 / 47.13 seconds on these three tests,
versus Strong 5.50 / 7.16 / 7.85 seconds. These are single-run timings with
different output sizes and cache states, not a throughput benchmark.

All 12 jobs completed. All source hashes remained unchanged and restored opacity
matched. No game replacement folders were written; Apply remained unavailable.
No VR movement, tile repetition or atlas UV-rendering validation was performed.
The full automated suite passed 129 tests; both exported Balanced graphs also
passed installed-node required-input and UI-link checks. Interactive UI import
has not been tested.

Reports and equal-size full/detail sheets:

- `validation/local-only/rich-material-preview/c710c5eda4314d778a9ce7ea7c4145cd`
- `validation/local-only/rich-material-preview/a8db55f671ec49cb9dccc500143ebb13`
- `validation/local-only/rich-material-preview/fc15dda7fff348fba732de906f09eb07`

Repeat, substituting the original dump path:

```powershell
python -m unittest discover -s tests
python tools/test_rich_material_preview.py --source 'C:\path\original.png' --routes Strong_Believer,PBRify_SR_4x,PBRify_Rich_8x,PBRify_Rich_Balanced_8x
python tools/summarize_rich_balanced.py 'validation/local-only/rich-material-preview/RUN_ID' 0.46,0.40,0.77,0.55
```

The final coordinates select a normalized region; choose the same physical region
in every candidate. SUPIR remains excluded because its prior previews were black.
