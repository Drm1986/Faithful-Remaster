# Faithful Remaster v11.10.73 — Material Recovery / Recreate Pipeline Repair

## Root cause verified
`faithful_universal.py` replaces `Worker.process_one()` at runtime. Versions v11.10.70–72 added resolution/material tuning to the core worker, so those enhancements were bypassed for the actual universal backend route. This also explains why Strong Believer Material Rich and Aggressive outputs were byte-for-byte identical and why Material recovery log messages were missing.

## Fixed
- Apply SDXL Material Rich / Aggressive / Balanced tuning in the **actual universal ComfyUI submission path**, to a private in-memory workflow copy. Never rewrite bundled workflow files.
- Pass the modified ComfyUI API graph all the way to `/prompt` instead of silently reloading the untouched graph.
- Apply optional additional learned SR (2K / 4K policy) through that route, with the original alpha treated independently.
- Recreate Selected now bypasses both on-disk result reuse and the hash cache for selected paths. Existing replacement output is preserved until the new file is successfully validated and atomically saved.
- Propagate current per-texture detail choices directly from the Texture Manager to selected-only or active worker, eliminating stale worker/profile override state.
- Split cache keys by detail style, material, small-texture boost and resolution policy to avoid cross-preset collisions.
- Keep Create Rules and the tiny-texture guard available in the universal worker; legacy cutscene/dynamic flags default OFF unless explicitly enabled for the profile.
- Live Logs show **Effective detail**, **Material recovery** with real steps/denoise/ControlNet, **Submitted workflow settings**, full save path, and actual SR status.
- Fail loudly if a requested material tune cannot be applied, rather than silently outputting Faithful settings.

## Test coverage
- Verified the prior outputs uploaded by the user are byte-for-byte identical.
- Tested the installed universal worker (not only the core worker), with a mocked ComfyUI server route: Material Rich changes KSampler to 6 steps / 0.345 denoise for a 256x256 Stone texture; Aggressive changes it to 8 steps / 0.465. Actual submitted API dictionaries differ.
- Tested Force Recreate with existing output and hash cache enabled; verified it runs again instead of returning cache_hit_restored.
- Tested failed backend job: previous replacement remains unmodified.
- Tested optional AI detail SR path to 2K and independent alpha preservation with a stub model.
- Tkinter GUI starts and updates successfully in a virtual display. Both Python modules pass py_compile; ZIP passes CRC validation.

**Not yet tested:** real ComfyUI/RTX 5080 image quality, runtime VRAM peak, emulator in-game replacement correctness.

## How to verify on Windows
Select the same texture, set its material to Stone, then right-click **Recreate with Material Rich** and **Recreate with Aggressive Reconstruction** one at a time. Keep a copy of the first output before regenerating. Check Live Logs for `Material recovery [...]` and `Submitted workflow settings`. Source images remain untouched.
