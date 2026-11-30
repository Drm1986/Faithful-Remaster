> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Native-model isolation and original-detail projection — 2026-10-28

## What the isolation test found

Ran 21 ComfyUI jobs: five installed native 4x upscalers, Strong's native merge,
and current Strong on three original opaque textures. No model was downloaded
and no existing profile changed. All candidates had the same native 4x dimensions.
Strong used seed 531012038478315; the native SR models are deterministic/no-seed.

On the GPTE41 stone, average source-grid RGB error was 5.63033 for UltraSharp,
10.85514 for RealESRGAN, 6.80941 after Strong's merge, and 6.50067 after Strong's
current final stage. Original-grid contrast ratios were respectively 0.6419,
0.3559, 0.5589 and 0.5848. These are consistency measurements, not visual scores.

The merge contributes to loss of this stone's fine contrast. The final stage
partially restores it; removing diffusion alone does not address the whole issue.
This finding is specific to the tested samples, not proof that RealESRGAN is
inferior on every texture. No native model passed every strict local region of
this stone. Some source texture may itself be noise/dither, which the SR models
smooth deliberately. No high-resolution ground truth exists for this test.

## Source detail experiment

Added `source_detail_projection.recover(source, candidate, output)` as an
**experimental, offline preview operation**. It has not been inserted in the
live Worker or Material Lab Apply path.

The operation compares each candidate's area-reduced source grid to the original,
resizes the measured residual using bicubic interpolation, and applies four
bounded correction passes. Default strength is 0.85; total change is limited
to 32 RGB levels per channel. It preserves the candidate's opaque alpha.
Source and candidate cannot be overwritten. Only opaque, uniformly scaled
4x/8x images are accepted. It uses Pillow, not another generative model.

Nine corrected outputs were tested: Strong, UltraSharp and PBRify on each sample.
All nine passed the strict source-grid consistency floor, preserved alpha and
left both source and baseline hashes unchanged. The operation took 0.0132–0.3846
seconds on these local outputs. Live real-image correction tests used 4x outputs.

For the stone, Strong's source-grid error fell from 6.50067 to 0.44415. This
reflects the explicitly optimized consistency objective; **it is not independent
evidence of improved visual quality** and must not be used by itself to unlock Apply.

Visual review: the stone regains more of the original granular contrast. The
character atlas also regains source grain/noise, including on skin. This is not
an automatic improvement for faces or smooth surfaces. It restores measured
low-resolution contrast, not unknown high-resolution fibers, pores or geometry.
No VR movement, shimmer, seamless-repeat or UV-rendering validation was done.

## Review files

Native model isolation:
`validation/local-only/native-material-models/dcf3c5ada997419aa1c43fd6f19d2b74/`

Original-detail experiment:
`validation/local-only/source-detail-projection/01e22b160e9f485cad2f756e5fc1e7fa/`

Samples are numbered consistently:

- `0`: GPTE41 stone `d4e4a7e271615f96`, 128x128 original.
- `1`: GPTE41 character atlas `085073839a99b0d1`, 256x256 original.
- `2`: Conker stone `E2E0AF25`, 64x32 original.

Each sample directory has `comparison.png`. Source correction results have
`Strong_current_projected.png`, `UltraSharp_projected.png` and `PBRify_projected.png`.
Reports always mark Apply unavailable; emulator replacement folders were not written.

## Changelog and repeat checks

- Added native-stage isolation tool and source-grid consistency preview module.
- Added tests for an exact-source fixed point, bounded contrast recovery,
  immutable input files, opacity guards and invalid scale rejection.
- No stable workflow, profile or quality threshold was changed.

```powershell
python -m unittest discover -s tests
python tools/compare_native_material_models.py
python tools/test_source_detail_projection.py
```

The first live tool requires idle ComfyUI on localhost:8188 and the installed
weights/local samples. The offline correction tool refers to the recorded native
comparison run above to keep the input baseline fixed. Adjust that path explicitly
when evaluating another run. These commands write diagnostics only.
