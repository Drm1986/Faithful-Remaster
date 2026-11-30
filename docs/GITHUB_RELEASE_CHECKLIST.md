# Release checklist

This is for maintainers. Documentation-only corrections can be published on main
without changing application VERSION or replacing a previously verified ZIP.

## Source and documentation

- [ ] Confirm the intended owner/repository/branch and inspect any remote changes.
- [ ] VERSION, title, README, release tag and package name agree for an app release.
- [ ] Current [documentation index](README.md) agrees with the actual code/JSON.
- [ ] Model filenames/nodes come from the bundled live graphs, not an old experiment.
- [ ] Historical notes and old screenshots are clearly identified.
- [ ] Local links and heading anchors resolve in the public snapshot.
- [ ] No profiles, caches, credentials, private logs, game dumps or model weights.

## Application and Windows ZIP

- [ ] Run `python -m unittest discover -s tests -p "test_*.py"` and record actual results.
- [ ] Build with [pinned packaging requirements](../packaging-requirements.txt):
  `python tools/build_windows_release.py`.
- [ ] Run `python tools/test_windows_bundle.py` on the **actual extracted ZIP**:
  no Python on child PATH, unrelated working directory, private AppData, frozen
  GUI/modules/data/icons and TLS context with verification enabled.
- [ ] With an available test ComfyUI, set `FAITHFUL_SMOKE_COMFY_URL` and
  `FAITHFUL_SMOKE_COMFY_ROUNDTRIP=1`; verify upload, prompt, poll and download.
- [ ] Check affected real processing routes, dimensions, alpha and cache replay.
- [ ] State what was tested separately from gameplay/VR or clean-VM validation.

## Publication

- [ ] Commit reviewed source/docs; build the release from the intended code.
- [ ] Upload ZIP and SHA256 file to a draft; verify sizes/digests before publishing.
- [ ] Publish the intended version as Latest and verify its tag/target.
- [ ] Download the public ZIP and compare its hash with the tested package.
- [ ] Confirm README/current-guide links and old-release correction notices.

Do not quietly replace an existing version's verified binary with different code.
Use a new version for an application fix; preserve historical releases and checksums.
