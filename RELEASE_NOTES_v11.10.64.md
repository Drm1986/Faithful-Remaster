# Faithful Remaster v11.10.64

Launcher hotfix.

## Fixed

- `run_gui.bat` no longer hardcodes v11.10.46.
- `run_gui.bat` now reads the version from `VERSION`.
- Launcher now tries `py -3` first, then falls back to `python`.
- Hidden VBS launcher also uses a `py -3` / `pythonw` / `python` fallback.

## Notes

If Python is not installed, install Python for Windows and enable **Add Python to PATH**.
