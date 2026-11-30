> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Validation results - 28 October 2026

Implementation build: **11.10.81-dev**, based on the local v11.10.80 source package. No Git history or upstream remote was present in the selected workspace. Installed application copies were preserved.

## Automated verification

- **17/17 tests passed** with the bundled Python runtime, Pillow 12.3.0 and Tk 8.6. This includes three real Tk lifecycle tests using a substitute inference runner; generation, settings changed during work, initial disabled Apply and closing during work passed.
- Syntax compilation passed for the application, universal backend helper, all four Lab modules and the optional live-test script.
- Guard tests cover both rejection and backup/commit behavior. The positive measurement fixture is synthetic grain: it demonstrates why numerical passage alone is insufficient and visual review remains mandatory.
- Initial tests exposed Windows temporary-directory access restrictions; fixtures now use an isolated directory under `tests/.tmp`. The UI test also exposed a pending Tk timer after closing, which was fixed by cancelling window-owned timers. Final run completed without errors or Tk callback warnings.

## Real local ComfyUI comparison

Two independent passes were submitted using the existing bundled Strong Believer SDXL/Tile graph and the actual stone texture from the earlier Lab experiment:

- Original: `tex1_256x256_bc84208656b0391e_14.png`, **256 x 256**.
- Current baseline: the same mapped texture filename, **4096 x 4096**.
- Reference: user-supplied **Screenshot 2026-10-27 012152.png** (stone blocks).
- Reconstruction Strength **Balanced**, Reference Influence **Balanced**, Stone, seed **42**.
- Both candidates and the baseline comparison use **1024 x 1024**. The untouched native baseline is separately snapshotted. This is explicitly **preview only** because of the existing Lab processing cap.
- Local service returned ComfyUI 0.33.1 on NVIDIA RTX 5080. The first restricted connection could not open a socket; the subsequent permitted local-service check and all four submitted passes succeeded.

| Candidate | Fine-detail change | Worst 64px local detail loss | Low-frequency shift | Gate |
| --- | ---: | ---: | ---: | --- |
| Restore from Original Dump | -0.727 | 1.5056 | 0.536 | Keep baseline |
| Enhance Existing Output | -0.470 | 1.0376 | 0.290 | Keep baseline |

These figures concern the baseline-protected selective candidates. Both candidates lose measurable fine detail, so **Apply is blocked** independently of the native-resolution safeguard. The reported **15.7%** is safe-region coverage, not an improvement percentage. No texture was applied, no output was downgraded, and no game mapping was changed. Final hashes of the live original, baseline and supplied reference matched their run snapshots.

Before the reference was supplied, a separate smoke comparison ran with no external reference: Restore -0.734 / Enhance -0.472 fine-detail change, both Keep baseline. It is not a reference-assisted comparison.

Full reference-assisted report and genuine generated previews are saved locally at:

`validation/local-only/comparisons/e2f36ce9f18848ee9ef8e567d047af19/comparison.json`

The report records input/candidate hashes, graph hash and settings. Local artifacts contain user/game textures and are excluded from source control. Do not redistribute them.

## Remaining constraints

This implements the workflow; it does **not** establish an improved stone texture. The original reference-assisted experiment now has a controlled rerun, and its result is rejection. No in-game visual approval occurred and no full-resolution 4K synthesis was attempted. A future full-resolution/tiled pipeline would need separate design and validation before the current 4K texture could be replaced. Automated image measurements cannot prove preserved artistic style or distinguish all plausible detail from hallucination.
