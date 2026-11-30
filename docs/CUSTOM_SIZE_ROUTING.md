# Custom size routing

In **Profiles**, choose the **Main workflow** from Clean Heart, Strong Believer
and Fruitful Seed. Enable **Route by original size**, enter a threshold from
1–4096 source pixels, choose a fallback and **Save Profile**.

The rule uses the **shortest side of the original dump**, before enlargement.
Below the threshold uses fallback; exactly at or above it uses Main.

Example: Main Fruitful, threshold 64, fallback Strong. A 32x128 original uses
Strong; a 64x64 or 128x256 original uses Fruitful. The suggested 64 threshold
is a starting value, not proof of which model is best for every small texture.

Routing is optional and saved per game. Explicit per-texture mode overrides win.
Main and fallback can be the same. When routing is enabled, the generic pre-Comfy
tiny-size skip does not discard an input before its chosen route can handle it.
Effect, stencil, thin-texture and source-detail safeguards still apply.

The route does not set final dimensions: [output resolution](OUTPUT_SCALES.md)
is applied separately. Eligible cutouts use [Separate Alpha](SHARED_SEPARATE_ALPHA.md);
switching routing on/off does not enable or disable that policy.

**Compare modes bypasses live size diversion** and tests each named mode at
native 4x. Its Fruitful column is not secretly the small-texture fallback.
Previews do not change the game's replacements. To use new saved settings for an
existing output, deliberately Recreate selected after checking the preview.
