# Faithful Remaster v11.10.62

## Added

- Added **Close ComfyUI** button in the Dashboard and Settings > Workflows & Backends.
- Faithful Remaster now closes ComfyUI processes it started when the app window is closed.

## Behavior

- Automatic close-on-exit only terminates ComfyUI process trees started by the current Faithful Remaster session.
- The manual **Close ComfyUI** button can also close the configured external ComfyUI portable/root process after confirmation.
- Closing Faithful Remaster still counts as a manual stop, so it will not trigger the "Shutdown PC when current project finishes" option.
