# Faithful Remaster v11.10.65

Launcher hotfix.

## Fixed

- Fixed the broken v11.10.64 launchers.
- `run_gui.bat` now reads the version from `VERSION`.
- The visible launcher tries `py -3`, `python`, `pythonw`, then `pyw`.
- The silent VBS launcher delegates to `run_gui_hidden.bat` instead of using fragile inline quoting.
- Added `run_gui_debug_console.bat` for troubleshooting startup errors.

## Notes

Faithful Remaster still requires a working Python installation when running the Python package.
