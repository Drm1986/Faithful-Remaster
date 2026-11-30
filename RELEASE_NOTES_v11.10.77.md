# Faithful Remaster v11.10.77

## Material Edge Guide (opt-in)

- Dashboard → Material Detail Recovery → **Edit material detail settings** → enable **Edge Guide (protect original material contours)**.
- Select an explicit supported material such as **Stone**; `Auto` does not infer materials and will not apply Edge Guide.
- Use Material Rich or Aggressive Reconstruction, and optionally target 4K. Edge Guide acts on the 4x output **before** learned 4K SR.
- Edge Guide applies a conservative source-edge-based contour correction while retaining generated material grain. It **does not generate new material detail by itself**; generated detail still comes from SDXL/ControlNet. It uses Pillow and no extra Comfy models.
- Edge Guide and Structure Lock both default OFF for **new profiles**, but previously saved settings remain as-is.
- Log: `Material Edge Guide: applied (original contours guided with AI grain retained; source_edges=...%; mean_rgb_delta=...)`.
- Genuine transparency/masks, UI/atlases and non-RGB image types are protected; nothing is moved or deleted.

## In-app A/B comparison

1. In Texture Manager, select one active texture whose output already exists.
2. Right-click → **Save current output as A/B baseline**. This makes a user-initiated copy in the current game profile's `comparison_baselines` folder (extra disk space required).
3. Recreate the selected texture with the desired style or Edge Guide option; selected-only recreation runs without starting full Watching.
4. Right-click → **Compare A/B baseline vs current**. Move the slider to wipe between the two outputs.
5. Only the preview is resized; full-resolution outputs are unmodified. Baseline snapshots are never automatically removed.

## Quality and safety

- A correction can be very small if contours are already accurate. That is expected and prevents unnecessary modification.
- Aggressive Reconstruction still has higher risk of invented surface details. Inspect in Dolphin XR for shimmering and seams.
- Source architecture, 4K SR, Create Rules and reversible quarantine unchanged.
- Tests completed without real ComfyUI/GPU inference in this environment; evaluate on several real textures before bulk processing.
