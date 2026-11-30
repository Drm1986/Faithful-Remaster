# Faithful Remaster v11.10.48

This build fixes two Texture Manager regressions in the Unnecessary Dumps / Dump Pattern Trainer workflow.

## Fixed

- Right-clicking after selecting multiple textures now preserves the full multi-selection.
- `Add selected to Train Unnecessary Rule` now trains from all selected textures, not only the clicked row.
- Unnecessary Dumps candidate preview now renders directly and keeps a stable Tk image reference.
- Mark Safe now works from both the normal Texture Manager selection and the Unnecessary Dumps candidate list.

## Notes

- Unnecessary Dump rules still use reversible quarantine only.
- No permanent delete is performed by this feature.
- New rules still start as Warn only until approved for Auto quarantine.
