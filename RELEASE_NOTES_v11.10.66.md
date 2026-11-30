# Faithful Remaster v11.10.66

## Fixed

- Strengthened **Close ComfyUI** for ComfyUI portable launchers.
- The close routine now always attempts tracked process cleanup, configured-root cleanup, and localhost-port cleanup.
- Replaced fragile PowerShell-only port closing with direct `netstat` PID discovery plus `taskkill /T /F`.
- Added clearer log messages showing the PID listening on the configured ComfyUI port.

## Notes

If Windows refuses to terminate an external ComfyUI process, run Faithful Remaster as Administrator or close that process manually from Task Manager.
