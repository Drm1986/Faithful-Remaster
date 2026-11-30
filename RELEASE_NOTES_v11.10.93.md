# Faithful Remaster v11.10.93 — standalone Windows fix

Fixes the **Python was not found** error in the v11.10.92 Windows download.
That package contained a native launcher rather than a complete application runtime.

The Windows ZIP now bundles Python, Tcl/Tk, Pillow and the application modules.
Extract the entire ZIP and run **Faithful Remaster.exe**. No separate Python
installation or PATH change is needed for this download. Keep the included DLLs,
runtime folders, assets and workflows beside the executable.

The CMD launcher and shortcut creator point to the bundled executable. The new
icon and all v11.10.91 processing features are retained. ComfyUI, custom nodes and
model weights are still separate requirements; this update changes packaging,
not texture processing settings or game outputs.

Source checkouts still require Python/Pillow. Build instructions and frozen-startup
verification are documented in docs/WINDOWS_STANDALONE.md.
