# Troubleshooting — v11.10.95

## The app says Python was not found

Use the **Windows ZIP asset** from the [latest release](https://github.com/EmuDenXR/Faithful-Remaster/releases/latest),
not GitHub's Source code archive or the older launcher-only v11.10.92 download.
Extract the entire folder and run its EXE. Do not move the EXE away from its DLLs
and runtime folders. Source checkouts still require Python/Tkinter/Pillow.

## ComfyUI reports Offline

1. Confirm which backend the mode actually uses in **Settings → Workflows & Backends**.
2. Check the saved URL; the usual local one is `http://127.0.0.1:8188`.
3. Start ComfyUI manually or check the configured local start file. A remote
   server cannot be started merely by selecting its URL.
4. Check the ComfyUI console and the app's **Check Backend** result.

If the browser/API is healthy but the frozen app reports **Errno 2 / No such file
or directory**, upgrade to v11.10.95 or later. Earlier standalone bundles missed
SSL support data; even local HTTP health checks could fail before connecting.
The fix retains TLS certificate verification. A later **connection refused**
message means no server is listening at that URL/port, not the same missing-file bug.

Repeated auto-start attempts can follow an offline result. Resolve the status/error
before repeatedly pressing Start. Do not run multiple copies against the same batch.
[Frozen connectivity details](FROZEN_BACKEND_CONNECTIVITY.md).

## A node/model is missing or a job fails

Use the [exact model/node table](COMFYUI_MODEL_REQUIREMENTS.md). Fruitful needs the
official SeedVR2 extension plus its requirements; GLSLShader and image-size/math
nodes require a compatible ComfyUI build. Restart ComfyUI after changes. Profile
validation checks graph configuration; it does not replace a real successful job.
Read the first ComfyUI execution error rather than treating every failure as VRAM.

## The result looks like an enlarged original

Read the effective route and fallback messages in the log. Protected effects and
tiny-strip source-detail recovery can intentionally preserve source information.
Ordinary requested learned SR must not silently fall back to resizing on failure.

v11.10.94 corrected two general rules: processed white-stencil alpha was being
reset to the source, and Clean could bypass nonuniform-color continuous-alpha RGB.
Refresh comparison after upgrading; deliberately recreate existing outputs.
Models can still soften detail or invent features. Compare all modes and the
original; [routing](CUSTOM_SIZE_ROUTING.md) is a user choice, not a quality guarantee.

## Transparency or edges are wrong

Check whether the input is a cutout, continuous-opacity surface, glow or white
stencil; each has a different [alpha contract](SHARED_SEPARATE_ALPHA.md). Use an
explicit Effect / Glow material classification when appropriate. Keep the original
dump, review a preview and stop if coverage or details regress. Do not globally
threshold soft opacity to fix halos. Older cached previews regenerate under new
policy identities; old installed game outputs need deliberate recreation.

## 4K is smaller than expected / SR exceeds memory

Check **4K min short edge** and per-texture overrides. Use **Recreate selected at
4K (force)** only deliberately. The extra model's intermediate size can exceed
the final requested size; raising the final output target does not add VRAM.
Reduce the target or use a suitable budget rather than repeatedly retrying an
impossible intermediate. [Output resolution](OUTPUT_SCALES.md).

## The emulator still shows the original or old replacement

Check the exact Load folder, filename/subfolder mapping and replacement loading.
Reload the scene/game as needed; an old save state may not refresh texture caches.
For Azahar, verify Title ID/custom texture folder and required `pack.json`.
[Folder examples](setup_emulators.md).

## Wrong version, missing settings or old comparisons

Read the version in the app title and check the shortcut's target. Close the old
instance before opening a new extraction. Settings are shared under
`%APPDATA%\Faithful Remaster`; deleting that directory is not a normal upgrade step.
Compare is native 4x and independent of production target/size routing. Refresh
comparison regenerates a preview; it does not apply a game replacement.

For a bug report, provide the version, EXE path with personal details removed,
selected/effective mode, output policy, exact source dimensions and the relevant
error/route lines. [Reporting guide](../CONTRIBUTING.md).
