# General recovery routing correction (11.10.94)

There are no game IDs, texture hashes or special filenames in the corrected
production rules. The two reported Conker textures are validation examples only.

## White opacity-defined lettering

The existing stencil detector recognizes white glyphs whose RGB is either straight
white or matches premultiplied opacity. It runs the existing Separate Alpha workflow
without diffusion redrawing letters. Previously, composition and finalization restored
the source mask and erased the processed edges. The corrected route retains the
processed mask, validates its shape/coverage, and reconstructs RGB using the same
straight/premultiplied contract. The final RGBA pass reads alpha from A, so straight
white RGB cannot flatten it. Explicit legacy source-alpha policies are still honored.

This applies to every texture recognized by this detector, not arbitrary colored
text or unrecognized graphics. Clean Heart already uses its shared cutout alpha
workflow; the affected protected-stencil branches were Strong Believer and Fruitful.

## Continuous alpha and RGB recovery

For Clean Heart, nonuniform visible RGB with soft/continuous alpha no longer implies
an effect bypass. The normal learned RGB recovery route runs, while continuous alpha
is copied from the source at final size. Recognized/explicit effects and Clean's
flat-color continuous-opacity effects remain protected. Strong/Fruitful keep their
existing independent RGB/continuous-alpha behavior. This is a general pixel-data
classification rule, not an allowlist for the reported butterfly.

## Validation

Run `python -m unittest discover -s tests -p 'test_*.py'`.
Regression cases include unrelated filenames, 8x8 through 64x64 and rectangular
inputs, both stencil color encodings, processed-mask retention in Worker/Compare,
cache replay and retained glow/source-alpha protection. The Windows ZIP is also
extracted and its frozen GUI tested with Python removed from PATH.

Actual isolated before/after runs reproduced source-mask restoration on the 64x64
Nintendo tile and effect bypass on the 32x32 butterfly. After correction, the former
retained a distinct processed mask, and the latter ran learned RGB SR with exact
source alpha. Each affected route passed 4x/8x Worker dimensions and byte-identical
cache replay. Source/game hashes were unchanged. Evidence remains local under
`validation/local-only/resize-route-fix/`; copyrighted inputs/images are not distributed.

These fixes do not promise new detail for every input. Tiny-strip/source-detail
fallback and protected effects can intentionally retain source texels, and generative
routes can still invent detail. Gameplay/VR visual validation remains outstanding.
