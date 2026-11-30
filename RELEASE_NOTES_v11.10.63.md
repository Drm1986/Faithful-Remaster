# Faithful Remaster v11.10.63

## Fixed

- Improved Close ComfyUI reliability for portable `.bat` launchers.
- Added fallback close by configured local ComfyUI port when `python.exe` keeps serving ComfyUI after the launcher exits.
- Closing Faithful Remaster now uses the same robust ComfyUI close path when enabled.

## Notes

- Port fallback only targets local `localhost` / `127.0.0.1` URLs.
- Stop Watching still does not trigger PC shutdown.
