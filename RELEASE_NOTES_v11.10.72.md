# Faithful Remaster v11.10.72 — Selected-Only Recreate

### Main fix

Texture Manager's **Recreate Selected**, **Recreate with Mode**, and detail/resolution recreation no longer merely delete outputs and instruct the user to click Start Watching. Clicking Recreate launches a dedicated selected-only ComfyUI background job when no watcher is active.

- Recreates **only selected files**; never adds other game textures.
- **No Start Watching required** and no initial folder scan, large backlog, missing-output scans, or startup quarantine scan.
- ComfyUI auto-start is attempted when configured. The selected-only job waits a limited time for the backend, then reports a failure if it is still offline.
- During regular watching, MANAGER tasks stay prioritized ahead of High / Low queues. The already-active ComfyUI job finishes before the selected textures.
- Live Logs and Dashboard show progress. **AI processing is asynchronous**, so it begins immediately but completion takes the normal ComfyUI processing time.
- The **Stop** button cancels the remainder of a selected-only job; no automatic PC shutdown is triggered.
- Changing game profiles or starting another selected-only recreate while one is running is blocked for safety.
- Original texture dumps are never deleted; existing replacement outputs are only removed after the user confirms Recreate.

### Testing

- Python syntax compile passed.
- Isolated Worker test: only selected inputs processed; no folder scans; no other queues consumed.
- Existing-watcher priority test: manager selections run before HIGH / LOW.
- Tkinter GUI test in virtual display: UI starts and selected-only processing starts/completes using mocked image processing without Start Watching.
- **Not yet validated against a live ComfyUI instance on Windows or an RTX 5080.**

### How to use

Open **Texture Manager**, select one or more textures, then click **Recreate Selected**, **Recreate with Mode**, or right-click **Recreate at 2K / 4K / Material Rich**. Accept the confirmation. The selected-only job starts automatically; monitor **Live Logs** for completion.
