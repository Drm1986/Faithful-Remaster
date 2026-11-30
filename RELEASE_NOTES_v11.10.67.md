# Faithful Remaster v11.10.67

Memory / VRAM optimization build.

## Changes

- Added ComfyUI idle memory cleanup using the ComfyUI `/free` endpoint.
- Added Dashboard setting: **Free memory when idle**.
- Deletes Faithful Remaster ComfyUI output copies after successful RGB download.
- Reduced live watcher memory churn by streaming new-file detection instead of rebuilding and sorting full dump lists on every scan.
- Prevented Texture Manager from running heavy background rescans while its tab is hidden during watching.
- Replaced temporary queue length lists with generator counts to avoid extra memory spikes.
