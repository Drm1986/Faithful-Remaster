> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Texture Manager refresh — 11.10.87-dev

The list was deleted and reinserted in 350-row batches on each refresh, while the path/index map was already replaced. A new refresh or user selection could arrive during that partial rebuild. Selection recovery then worked from incomplete rows and could select the first texture. It also called `see()` on the selection, moving the viewport, and unnecessarily reloaded full-resolution previews. Repeated forced Refresh clicks could launch overlapping directory scans. Synchronous full garbage collection added another possible UI pause.

The replacement prepares the complete row model before updating Tk in one operation. No partial list is exposed to selection handlers. It preserves selected path identities, multi-selection, active row, range-selection anchor, top visible texture/group offset and horizontal position. If a selected texture disappears from the current view, it clears the obsolete preview and retains the scroll neighborhood; it does not select row one. Initial list loading may select the first texture once. Switching profiles clears the old profile's view and cancels obsolete work.

Unchanged row models are left untouched. Scan requests use one background worker with one coalesced pending refresh. Preview requests use one decoder plus the latest pending selection; generation checks prevent older results appearing after a new selection or cleared view. Unchanged source/output paths, modification times and sizes reuse the loaded preview. A newly created/changed output still reloads. Search waits 180 ms after the latest keystroke; explicit filters and sorts remain immediate. The scan completion no longer performs full GC on the UI thread, and empty override sets avoid unnecessary per-path key resolution.

## Validation

**105 automated tests passed**, including 14 manager regressions using real Tk widgets:

- Selection, multi-selection, active/anchor paths and scroll preservation across status changes, reordered/new rows and grouped headers.
- Horizontal viewport preservation, removal without first-row reselection and atomic 10,000-row insertion.
- Repeated manual Refresh coalescing, profile-change cancellation and stale-result rejection.
- Latest-only preview decoding, unchanged-preview reuse, changed-output reload and cleared-view invalidation.
- Debounced search, including application of the final query.

A read-only scan used the actual Conker Dump and Load paths with a minimal real Tk manager harness. It indexed **1,927 originals** in **4.385 s**, then performed 30 status refreshes with unchanged selection/viewport. Median refresh was **22.003 ms**, maximum **27.302 ms**, and maximum UI heartbeat gap **26.674 ms** during that run. Directory scans remain dependent on disk speed. These measurements exclude the full application's GPU/game workload, visual metadata filters and substantial per-texture override sets; they are not a guarantee of identical timing on every pack.

Report: `validation/local-only/manager-refresh-runtime.json`. No game texture, original dump, production profile or processing cache was written. The AI processing pipeline version is intentionally unchanged for this UI-only release.

```powershell
py -3 -m unittest discover -s tests -v
py -3 tools/test_manager_refresh_runtime.py
```

The second command expects the local Conker directories and writes its report only under this workspace. Close the running older instance, then use **Run Faithful Remaster.cmd** to load 11.10.87-dev. Texture recreation is unnecessary for this refresh correction.
