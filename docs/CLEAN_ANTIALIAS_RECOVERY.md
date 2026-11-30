> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Clean Heart antialiased cutouts bypassed learned recovery

The two supplied originals were correctly saved at 8x but had taken the wrong route:

| Original | Source | Output |
|---|---|---|
| CONKER BFD#C389A00E#0#3_all.png | 16x16 | 128x128 |
| CONKER BFD#0638B92B#4#1_all.png | 8x12 | 64x96 |

Both have soft alpha around a near-opaque cutout (`edge_alpha=True`), rather than a detected light/glow. The generic classification treated any soft alpha as effect-safe. Strong/Fruitful already separated RGB recovery from opacity, but Clean Heart retained the generic classification and therefore executed deterministic protected resizing, including at 8x. Successful sizing was not evidence of successful learned recovery.

Clean Heart (`midway`) now distinguishes detected antialiased cutouts from protected effects. Such cutouts run the existing RealESRGAN native RGB SR branch, then requested extra SR for 6x/8x, and recover the original opacity at final dimensions. No diffusion redraw of tiny glyphs is introduced. Explicit Effect/Glow, detected radial lights, fully transparent maps and uncertain continuous Clean opacity keep their protected route. External command backends retain conservative legacy classification. The same classification is used in production and Compare modes; Compare still runs its named workflow at native 4x and ignores size routing.

The route's `effect_safe` value participates in the alpha cache fingerprint, so old protected-resize cache identities differ from the corrected learned route. Existing game files are not automatically overwritten: restart the app, select the affected textures and use Recreate selected. Compare modes → Refresh can be used first to inspect the native differences.

## Actual validation, 2026-10-29

Both exact supplied originals ran through the real ComfyUI Worker with Clean Heart and 8x in isolated copies. Output sizes were 128x128 and 64x96; both logged successful learned extra SR, and both cache replays were byte-identical. Alpha matched the resized original exactly. Mean RGB changes relative to current game output were approximately (8.92,8.21,4.24) and (30.89,31.02,31.03), confirming these were not identical copies of the protected resize. This measures change, not aesthetic superiority. Source and current game hashes stayed unchanged.

Evidence: `validation/local-only/size-routing/f8cf4b49ccc643a38af56aad2742e6d0/report.json`, per-case events and `clean_cutout_comparison.png`. Repeat locally with `python validation/run_size_routing.py --clean-cutouts` while local ComfyUI is idle. Regression tests cover antialias-vs-effect classification, cache-route separation, actual Worker native/extra SR calls and alpha, and Compare exclusion from routing.

Visually the F becomes clearer, but its silhouette remains constrained by the original 8x12 source alpha. The circular icon also changes color/detail appearance; no universal quality win or in-game/VR improvement is claimed. These previews were not applied over the user's game outputs.
