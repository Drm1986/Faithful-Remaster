# Faithful Remaster v11.10.69

## Startup crash fix

- Fixed the v11.10.68 crash on application startup (`AttributeError: free_comfy_memory_var`).
- Initialized the Dashboard `Free memory when idle` Tk variable before the Dashboard UI is built in V11App.
- Kept the resource optimizations introduced in v11.10.68 unchanged.
- Verified that v11.10.68 reproduced the crash and that v11.10.69 stayed open during a graphical smoke test under a fresh configuration.

## Notes

Run with `run_gui.bat` or `run_gui_debug_console.bat`. This is a Python-source Windows package, not a recompiled standalone EXE.
