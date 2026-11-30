# Faithful Remaster v11.10.50

### Changed

- Renamed **Texture Manager > Unnecessary Dumps** to **Texture Manager > Create Rules**.
- Renamed the context menu action to **Add selected to Create Rule**.
- Updated labels to avoid implying that every rule target is always unnecessary; rules can also be used to catch mistaken/important pattern cases and mark them safe.

### Improved

- Create Rules quarantine now uses one stable per-game/profile quarantine area instead of creating a new timestamped folder for every quarantine action.
- Each Create Rules quarantine operation is tracked by a manifest `batch_id`, so **Restore Last Batch** still works without folder spam.
- Selecting **Filter > Quarantined** now forces a full quarantine refresh so the Texture Manager shows all quarantined files for the current game/profile, not only the last action.

### Safety

- Create Rules still uses reversible quarantine only.
- No permanent deletion is performed.
- Existing old quarantine session folders remain readable/restorable.

