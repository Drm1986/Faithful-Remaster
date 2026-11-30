# Shared Separate Alpha (11.10.91-dev)

Clean Heart and Strong Believer previously restored the original alpha mask after
RGB recovery, bypassing the Separate Alpha graph. Fruitful already used that graph.
All three modes now enable it for eligible cutouts. No extra UI switch is needed.
Restart Faithful Remaster and Refresh comparison; old cache entries use a different
route fingerprint and cannot hide the new behavior. Existing installed game outputs
are unchanged unless explicitly recreated/processed under the user's overwrite policy.

The runtime adapter in `separate_alpha_workflow.py` clones the exact nodes/settings
from `workflows/Faithful_Alpha_Workflow_API.json`, using 4x-UltraSharpV2 on original
opacity. Its mask is attached to the existing RGB route, with only the Comfy
inverse-mask conversion needed for JoinImageWithAlpha. Cutout RGB still uses the
same learned-SR route as before; this change does not introduce diffusion on it.
Normal opaque jobs skip alpha inference. Source-detail recovery can repair RGB
without replacing the processed alpha. Final 6x/8x/2K/4K sizing retains the mask.

Explicit effects/glows and continuous opacity keep original-alpha protection.
Protected lettering/stencils and thin-texel recovery retain their specialized
contracts. External-command backends retain source alpha; the shared Comfy graph
cannot be presumed available there. Invalid/flat/inverted/unrelated processed
masks are rejected before overwriting an existing replacement.

## Verification

`python -m unittest discover -s tests -p 'test_*.py'`

`python tools/validate_clean_strong_alpha.py` runs real inference on private copies
of the supplied CONKER BFD#71E72D4C#0#2_all.png against local ComfyUI port 8188.
Actual source size is **32x55**, with binary cutout opacity. Both modes passed:

| Policy | Actual output | Alpha/cache |
| --- | --- | --- |
| Native 4x | 128x220 | Processed mask retained; identical cache replay |
| 8x | 256x440 | Processed mask retained; identical cache replay |

Both native comparison previews passed too. Masks differ from plain original-mask
resizing; original dump/game SHA256 remained unchanged. Visual inspection of
`validation/local-only/seedvr2-integration/clean-strong-alpha/comparison.png` showed
smoothed cutout outlines rather than the previous blocky source-mask boundaries.
The lower atlas strip still contains ambiguous fine content; smoother edges do
not establish recovered semantic detail. No in-game/VR validation was performed.

Reports and logs are under
`validation/local-only/seedvr2-integration/clean-strong-alpha/` and
`validation/local-only/all-separate-alpha-tests.log`.
