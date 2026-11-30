# Faithful Remaster v11.10.76

## Material Structure Lock fix

- Fixed a no-op when input/output images were encoded as RGBA with fully opaque alpha (A=255).
- Structure Lock now safely adjusts RGB without stripping the opaque alpha channel.
- Real transparent/masked images, UI, mixed atlases and grayscale images remain protected.
- Live Logs report applied/skipped reason, mean absolute RGB pixel change, and alpha state.
- Structure Lock remains optional, and Force Recreate still bypasses cache.
- No changes to the proven 4K upscale workflow.

## Recommended test

Run one stone texture at Material Rich with Structure Lock OFF and ON; keep the same material style/resolution, save each output separately, and compare. Search Logs for `Material Structure Lock: applied`.
