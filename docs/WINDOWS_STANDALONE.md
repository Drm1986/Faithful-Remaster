# Standalone Windows distribution — current build

Use the current [Windows ZIP](https://github.com/EmuDenXR/Faithful-Remaster/releases/latest),
v11.10.95 or later. v11.10.92 contained a Python-dependent launcher; v11.10.93
introduced the standalone runtime; v11.10.95 also fixes missing SSL support data
that could cause false Offline/Errno 2 results.

Download the Windows ZIP, extract the entire folder and run Faithful Remaster.exe.
Python 3.12, Tcl/Tk, Pillow and the app modules are bundled. Do not copy the EXE
out of that folder or remove its DLLs, runtime/data folders or workflow assets.
ComfyUI, custom nodes and model weights remain separate.

## Build from source on Windows

Use Python 3.12 with Tk installed, in an isolated virtual environment:

```powershell
py -3.12 -m venv .venv-package
.venv-package\Scripts\python -m pip install -r packaging-requirements.txt
.venv-package\Scripts\python tools/build_windows_release.py
.venv-package\Scripts\python tools/test_windows_bundle.py
```

The build uses PyInstaller onedir with its contents directory beside the EXE,
so both APP_DIR and module-relative workflow paths resolve within the bundle.
It retains the new multi-resolution icon. No installed Python or source launcher
is used to run the Windows release. The root source checkout intentionally does
not ship an old launcher EXE; run its CMD/Python entry point instead.

## Release check

`tools/test_windows_bundle.py` extracts the actual ZIP into a new path with spaces,
launches the bundled EXE from an unrelated working directory, strips Python/Py
from the child PATH and removes Python environment overrides. AppData is isolated.
The real GUI is constructed, its Win32/header/window icons are checked, all three
workflow profiles are validated and module-relative alpha/baseline files are loaded.
The report verifies frozen execution and that Tk/Pillow extensions load from the
extracted release directory, not a development runtime.

TLS context creation is checked with certificate/hostname verification enabled.
To exercise a real available test API, also set `FAITHFUL_SMOKE_COMFY_URL` and
`FAITHFUL_SMOKE_COMFY_ROUNDTRIP=1` before running the ZIP check; it uploads a small
synthetic image, submits a built-in Scale/Save graph, polls and downloads its result.
[Network validation details](FROZEN_BACKEND_CONNECTIVITY.md).

This catches the packaging gap that source-only tests missed. It is not a clean
Windows VM test or a guarantee about every Windows installation. Model inference,
gameplay and VR remain separate checks. The app does not change existing game
outputs during this startup check.
