> **Archived development / experiment note.** This describes an earlier build or experiment and can contain superseded model, alpha, resolution or setup instructions. For the current release use the [documentation index](README.md). Private validation paths/scripts and test images mentioned below are not part of the public download.

# Tile repetition preview — 2026-10-29

Reopen Faithful Remaster, open a processed opaque material in Material Synthesis
Lab and generate either comparison. Enable **Repeat 2x2 (tiles)**. All three
columns repeat at the same comparison resolution. In fit mode tiles are reduced
before repetition to avoid allocating an unnecessarily large image. Enable
**100% comparison pixels** to inspect actual comparison pixels; the view starts
at the tile join, and dragging pans all columns together.

Use this for materials intended to repeat. A UV atlas or a nonrepeating texture
can legitimately show joins. This mode does not make a texture seamless and
does not show how a particular game's mesh, wrapping modes or VR renderer behave.

## Changes

- Added a display-only repetition control. It does not regenerate candidates,
  modify saved output sizes, change reports or overwrite source/baseline images.
- Switching repeat/raw view clears visual-review confirmation. Existing Quality
  Gate rules and the experimental Strong Apply block remain intact.
- Preserve every pixel/alpha value in the standalone repeat operation, including
  rectangular inputs. Native view retains pixel scale; fit view stays bounded.
- Block native repeated previews above 16 million pixels before allocating the
  repeated canvas. Explain the limit in view, including after previous panning.
  Empty/error views reset their viewport so feedback cannot remain off-screen.
- No model, live profile, pipeline default or processing setting was added.

## Verification

**151 automated tests pass.** New tests verify exact RGBA quadrant duplication,
fit/native size behavior, memory guarding, reduction revealing a seam change
hidden at native resolution, and actual Tk rendering/review reset. Tests confirm
repeat toggling performs no inference and leaves candidate evidence, original
and baseline files unchanged. Oversized-view feedback remains visible after pan.

Three recorded Strong/tone-only pairs were also inspected at native resolution
and after 2x and 4x BOX reduction. Native opposite-edge differences matched the
baseline exactly. Reduction changed those edge measurements slightly: the largest
absolute mean delta across these samples/directions was 0.145834 RGB levels.
This is a static diagnostic measurement, not proof of VR stability or no seams.
The stone repetition visibly contains joins in both versions; preserving the
baseline edge does not prove that the asset was seamless or intended to repeat.

No extra ComfyUI job was needed for this review, and all input hashes remained
unchanged. Apply was not enabled. No texture correction or forced border repair
was performed. No game mip-generation, anisotropic filtering, temporal shimmer,
mesh UV mapping or headset test was conducted.

Evidence:
`validation/local-only/tile-repeat-review/70b261c9a11443f1b9c739221ed3e26a/`

The contact sheets use fit views; the reported edge measurements use the actual
native/reduced pixels before display resizing. An edge error by itself cannot
rank the quality of an atlas or establish that a material should tile.

Repeat checks:

```powershell
python -m unittest discover -s tests
python tools/review_texture_repeat.py
```

The review tool reads the fixed, recorded Strong comparison run referenced in
its source and writes diagnostics only. It never sends work to ComfyUI or writes
emulator replacement folders.
