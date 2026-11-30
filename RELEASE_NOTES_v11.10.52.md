# Faithful Remaster v11.10.52

This build improves Create Rules during live watching.

## Fixed / Improved

- Approved Create Rules are now applied immediately to newly dumped files before they enter HIGH priority.
- Added a final before-processing guard so a matching dump is auto-quarantined before ComfyUI work starts.
- Live matching is optimized: the watcher checks only new files, reuses cached approved rules, and reloads rules only when the rule or safe-list files change.
- Create Rules quarantine remains reversible and per game/profile. No permanent deletion is performed.

## Notes

Use Create Rules for repeated restart/cutscene/framebuffer patterns. New rules still start as Warn only until approved for Auto-Quarantine.
