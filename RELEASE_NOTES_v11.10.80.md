# Faithful Remaster v11.10.80

**Material Synthesis V2 — Selective Refinement**

After user tests showed that the reference-guided Lab often looked worse than the Strong Believer baseline, V2 is designed to protect already-good texture detail rather than replace the entire surface.

- Selectively merge AI proposals only into under-detailed material areas; protect source edges/engraving, stronger baseline details, black/white matte and UV borders.
- Side-by-side default comparison with V2 result; optional toggle shows unmodified raw SDXL candidate for diagnosis.
- Conservative quality gate measures fine detail, low-frequency structure drift and safe-region coverage; flags suspect/no-value output, defaults to **Keep baseline**.
- Quality warnings require explicit user override before Apply (still subject to confirmation).
- Preserve separate previews, original emulator output and existing backup behavior.
- Reject stale Apply if the baseline output changed after preview generation; warn on down-resolution.

**Important:** This is not a new AI model or a guarantee that missing original material detail can be recovered. Tests cover local image processing and GUI startup, not ComfyUI rendering on the user's GPU. Normal textures are unchanged unless the user explicitly chooses Apply.
