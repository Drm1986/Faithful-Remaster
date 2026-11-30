# Contributing and reporting problems

Include:

- Exact version from the app title and whether this is the Windows ZIP or source.
- Sanitized EXE/shortcut path if the wrong build may be running.
- Emulator/version and relevant game ID or filename identifier.
- Selected mode, effective size-diverted mode, source dimensions and output policy.
- Whether RGB, cutout alpha, continuous opacity, cache or mapping is affected.
- Minimal reproduction steps and relevant app/ComfyUI error or route-log lines.
- A synthetic or otherwise shareable small example when possible.

Remove personal paths, credentials and unrelated log content before posting.
Do not upload ROMs, ISOs, copyrighted texture packs or commercial model files.
Keep originals/game outputs separate while investigating a bug.

For source changes, run the automated tests. Runtime/packaging fixes also need the
actual frozen ZIP checks and affected real backend paths; passing source tests
alone did not catch the earlier launcher/SSL-data failures.
[Development/release checklist](docs/GITHUB_RELEASE_CHECKLIST.md).
