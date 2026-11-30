# Faithful Remaster v11.10.49

Speed, accuracy, and workflow optimization build.

## Improved

- Reduced live watcher overhead while large queues are active.
- Live scans no longer sort every file by mtime on every interval.
- Missing-output recovery keeps no-output terminal skips in memory during the session so they are not rechecked repeatedly.
- Texture Manager now records filename-derived dimensions without opening every image.
- Dump Pattern Trainer matching now prefilters by filename size/suffix before opening images or calculating hashes.
- Unnecessary Dumps tab now has an Active rule selector, so Show Matches, Approve, Disable, and Delete apply to the selected rule instead of always using the newest rule.
- ComfyUI temporary RGB and alpha outputs made by Faithful Remaster can now be removed after a successful save to the emulator replacement folder.
- ComfyUI upscaler-missing validation errors now include a clearer Faithful Remaster hint.

## Safety

- Unnecessary dump rules still use reversible quarantine only.
- No permanent deletion was added.
- User-approved Auto-quarantine remains opt-in per rule.
