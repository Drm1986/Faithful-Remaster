# Faithful Remaster v11.10.78 — Material Synthesis Lab

This **experimental, opt-in** Lab focuses on **clean surface texture quality and believable microdetail**, **not on making everything 4K**.

- One-texture preview from Texture Manager right-click → Material Synthesis Lab.
- Three real SDXL + Tile ControlNet refinement strengths: Subtle (5 steps / 0.18 denoise), Balanced (7 / 0.27), Rich (9 / 0.36).
- Material-specific conditioning for stone, plaster, wood, metal, fabric, and sand/ground.
- Optional user-selected reference material can transfer subtle high-frequency cues before ComfyUI diffusion; defaults to no reference.
- Preview generated at native-friendly **integer scale**, generally <=1024px on the longest edge. Higher output resolution is not required.
- Side-by-side baseline/current preview window; the emulator replacement file remains unchanged until the user explicitly approves **Apply preview to emulator**.
- Previous replacement backed up in a per-game folder before applying; original dump untouched.
- Separate Lab folder, no automatic processing or scanning of game-wide dumps, no new universal quarantine/delete rules.
- Guard excludes transparent/alpha mask, grayscale, palette, and very tiny inputs; no automatic material recognition.

## Notes

The Lab uses existing Strong Believer ComfyUI model requirements; no model redistribution. It adds a second diffusion pass (slower than normal processing). Actual image quality and VRAM behavior still require RTX 5080 / ComfyUI testing. Texture details from poor sources are plausible reconstructions, not necessarily original artist-authored detail. Compare results **inside the game** for seams, grain, and shimmer.

Run from `run_gui.bat` on Windows with Python and Pillow installed.
