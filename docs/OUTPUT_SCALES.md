# Output resolution — all three built-in modes

Choose **Dashboard → Output resolution** and **Save Profile**. Per-texture
resolution overrides in Texture Manager take priority over the game-wide setting.
Main/fallback size routing chooses a workflow; output resolution is a separate
policy applied to that chosen route.

| Selection | Behavior | Example from a 32x64 original |
| --- | --- | --- |
| Workflow native (4x) | Native workflow size | 128x256 |
| 6x | Exact original-source multiple | 192x384 |
| 8x | Exact original-source multiple | 256x512 |
| 2K | Extend the long edge toward 2048, preserving aspect | 1024x2048 |
| 4K | Long edge toward 4096, subject to the source-size gate | 2048x4096 when eligible |

Fruitful supports **all five choices**, including 2K/4K. Normal material routes
generate native 4x, then use the existing learned 4x SR stage and final resizing
when a larger target is requested. No native 6x/8x model or recovered detail at
every 2K/4K pixel is implied. Absolute targets do not shrink an already larger
native output, so 2K/4K are not universal maximum-size clamps.

## 4K gate and memory

Profile-wide 4K checks the shortest original edge against **4K min short edge**.
The current default is 128 source pixels; saved profiles may have a different
value. Ineligible originals are capped at a 2K long-edge target. Texture Manager's
**Recreate selected at 4K (force)** is an explicit per-texture override of that
gate. The existing memory/SR safeguards still apply.

The extra learned pass has its own intermediate pixel budget. A 4x pass on a
256x256 intermediate needs a 1024x1024 result even when the final request is only
512x512. Failed requested SR or an excessive intermediate budget refuses an
ordinary replacement rather than reporting a silent resize-only success.

## Alpha and protected routes

Eligible cutouts retain the processed Separate Alpha mask at final size.
Continuous opacity retains source alpha independently of RGB recovery. Recognized
white stencils keep their processed-mask/color convention; protected effects and
thin-source recovery can intentionally retain/rescale source information.
[Transparency rules](SHARED_SEPARATE_ALPHA.md).

6x/8x require the ComfyUI learned-SR backend; external-command backends do not
silently acquire that stage. Custom/external workflows must respect their declared
output scale and actual dimensions.

**Compare modes uses native 4x for controlled comparison**, independently of
production resolution and live size diversion. Selecting a new profile target
does not regenerate existing game files. Use Recreate selected deliberately and
inspect the effective route/resolution in logs before a batch.
