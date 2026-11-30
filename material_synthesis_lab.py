"""Opt-in Material Synthesis Lab for Faithful Remaster.

Controlled Restore / Enhance ComfyUI passes, with optional user-supplied
high-frequency reference conditioning. Material is selected explicitly.
Preview output is written to a separate per-game Lab directory; only a gated,
visually reviewed Apply action can replace an emulator texture.
"""
from __future__ import annotations

import copy
import hashlib
from pathlib import Path

LAB_LEVELS = ("Subtle", "Balanced", "Rich")
# Independent of SDXL reconstruction strength: affects only fine-frequency
# material cues from the optional user-supplied reference, not geometry/layout.
REFERENCE_LEVELS = ("Off", "Gentle", "Balanced", "Strong")
REFERENCE_STRENGTHS = {"Off": 0.0, "Gentle": 0.12, "Balanced": 0.24, "Strong": 0.42}
LAB_MATERIALS = ("Stone", "Plaster / Wall", "Wood", "Metal", "Fabric", "Ground / Sand")
# Limit the LAB's extra VAE/SDXL pass on 16 GB cards. Deliberately lower than 4K.
MAX_REFINEMENT_PIXELS = 1024 * 1024

LEVEL_SETTINGS = {
    "Subtle": {"steps": 5, "denoise": 0.18, "control": 0.97, "reference_strength": 0.14},
    "Balanced": {"steps": 7, "denoise": 0.27, "control": 0.94, "reference_strength": 0.24},
    "Rich": {"steps": 9, "denoise": 0.36, "control": 0.90, "reference_strength": 0.32},
}
MATERIAL_PROMPTS = {
    "Stone": "realistic finely weathered sandstone, mineral crystals, micropores, chipped grains, weathered stone roughness",
    "Plaster / Wall": "realistic aged limestone plaster, chalky granular surface, fine cracks and mineral weathering",
    "Wood": "realistic timber, aligned wood fibre, subtle pores, hand-carved wooden grain, weathered patina",
    "Metal": "realistic aged metal, metallic micro pitting, oxidation and brushed directional texture",
    "Fabric": "realistic dense fabric, individually discernible tiny fibers and woven textile microstructure",
    "Ground / Sand": "natural dry sand and soil grain, granular surface, subtle scattered mineral particles",
}


def preview_path(profile_dir, source_path, dump_folder, level):
    if level not in LAB_LEVELS:
        raise ValueError(f"Unknown Lab level: {level}")
    source = Path(source_path).resolve()
    base = Path(dump_folder).resolve()
    # A canonical per-game key prevents collisions for identically named textures.
    try:
        key = source.relative_to(base).as_posix()
    except ValueError:
        raise ValueError("Lab source must belong to the current game's dump folder") from None
    digest = hashlib.sha256(key.encode('utf-8')).hexdigest()[:16]
    return Path(profile_dir) / 'material_synthesis_lab' / f'{digest}_{level.lower()}_preview.png'


def build_refinement_graph(base_graph, level, material):
    """Build a REAL second SDXL img2img pass at 4x BASE resolution.

    Rewire from the generated first-pass PNG instead of upscaling it again.
    Uses only vanilla nodes already present in the bundled Strong Believer graph.
    Output is the VAE decode, not any optional GLSL sharpening stage.
    """
    if level not in LAB_LEVELS or material not in LAB_MATERIALS:
        raise ValueError("Select a supported Lab level and material")
    required = {"1": "LoadImage", "4": "SaveImage", "5": "VAEEncode", "6": "KSampler",
                "7": "ControlNetApplyAdvanced", "8": "ControlNetLoader", "9": "CLIPTextEncode",
                "10": "CLIPTextEncode", "11": "CheckpointLoaderSimple", "12": "VAEDecode"}
    for node_id, class_name in required.items():
        if str(base_graph.get(node_id, {}).get('class_type')) != class_name:
            raise ValueError(f"Lab requires bundled Strong Believer API structure ({node_id}: {class_name})")
    graph = {id: copy.deepcopy(base_graph[id]) for id in required}
    graph["5"]["inputs"]["pixels"] = ["1", 0]
    graph["7"]["inputs"]["image"] = ["1", 0]
    graph["4"]["inputs"]["images"] = ["12", 0]
    sampler = graph["6"]["inputs"]
    setup = LEVEL_SETTINGS[level]
    sampler["steps"] = setup["steps"]
    sampler["denoise"] = setup["denoise"]
    graph["7"]["inputs"]["strength"] = setup["control"]
    graph["9"]["inputs"]["text"] = (
        f"close-up faithful game material restoration, {MATERIAL_PROMPTS[material]}, "
        "organic physically believable clean fine surface structure, game diffuse/albedo texture, no lighting or cast shadows, "
        "original composition and engraved symbols exactly aligned, same shapes and silhouettes, "
        "consistent texture scale, original artistic color palette; NO new stones or carvings"
    )
    graph["10"]["inputs"]["text"] = (
        "new objects, invented lines, changed carvings, moving boundaries, alternate UV layout, "
        "overprocessed, sharpen halos, static noise, fake cracks, text, letters, tile seams, "
        "high frequency speckle noise, blotchy surface, plastic smoothing, excessive sharpening, noisy roughness"
    )
    # The backend changes LoadImage and SaveImage filenames on submission.
    from material_workflows import configure_refinement
    return configure_refinement(graph, level)


def validate_opaque_surface(path, material):
    if material not in LAB_MATERIALS:
        raise ValueError("Lab requires an explicit surface material (not Auto, UI or Mixed Atlas)")
    from PIL import Image
    with Image.open(path) as im:
        from texture_core import is_luminance_glow
        if is_luminance_glow(im):
            raise ValueError('Glow/light maps must use protected live recovery, not material synthesis')
        if im.mode in ('1', 'L', 'LA', 'P') or 'transparency' in im.info:
            raise ValueError("Lab excludes grayscale, palette, or mask textures")
        if 'A' in im.getbands() and im.getchannel('A').getextrema() != (255, 255):
            raise ValueError("Lab excludes textures containing useful transparency/alpha")
        if min(im.size) < 32:
            raise ValueError("Lab excludes tiny textures")
        return im.size


def inject_reference_microdetail(generated_file, reference_file, *, level, material, influence="Balanced", stage="pre"):
    """Edge-aware high-frequency transfer from a user's reference material.

    Works before the second ComfyUI pass; the diffusion stage integrates this
    *real* material texture rather than treating synthetic grain as finished.
    Does not modify alpha, base colors, seam edges, or the original dump.
    """
    if not reference_file:
        return {"applied": False, "reason": "no external reference supplied"}
    if level not in LAB_LEVELS:
        raise ValueError(level)
    if influence not in REFERENCE_STRENGTHS:
        raise ValueError(f"Unknown reference influence: {influence}")
    if stage not in ("pre", "post"):
        raise ValueError(f"Unknown reference transfer stage: {stage}")
    if influence == "Off":
        return {"applied": False, "reason": "reference influence OFF", "strength": 0.0}
    validate_opaque_surface(generated_file, material)
    validate_opaque_surface(reference_file, material)
    from PIL import Image, ImageFilter, ImageChops, ImageStat, ImageOps
    with Image.open(generated_file) as img, Image.open(reference_file) as ref:
        if img.width * img.height > MAX_REFINEMENT_PIXELS:
            raise ValueError("Lab detail pass exceeds safe VRAM/image budget")
        base = img.convert('RGB')
        # Cover rather than stretch, then resize to match source aspect.
        tex = ImageOps.fit(ref.convert('RGB'), base.size, Image.Resampling.LANCZOS)
        low = tex.filter(ImageFilter.GaussianBlur(2.4))
        high = ImageChops.subtract(tex, low, offset=128)
        # Input conditioning does most of the work; a *small* second transfer
        # after SDXL prevents the model washing the reference entirely away.
        # This stage touches high frequencies only, never large silhouettes.
        reference_gain = REFERENCE_STRENGTHS[influence] * (0.30 if stage == "post" else 1.0)
        neutral = Image.new('RGB', base.size, (128, 128, 128))
        detail = Image.blend(neutral, high, reference_gain)
        synthesized = ImageChops.add(base, detail, offset=-128)
        # Substantive contours should come from the actual source, not reference.
        edges = base.convert('L').filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES)
        # High-confidence edge areas get their original values.
        edges = edges.point(lambda v: min(255, max(0, (v - 18) * 3)))
        edges = edges.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
        # Fade the micro-detail adjustment to zero near UV tile borders.
        edge_fade = Image.new('L', base.size, 255)
        from PIL import ImageDraw
        edge_draw = ImageDraw.Draw(edge_fade)
        border = max(6, min(24, min(base.size) // 45))
        for j in range(border):
            c = int(255 * j / border)
            edge_draw.rectangle((j, j, base.width - 1 - j, base.height - 1 - j), outline=c)
        keep = ImageChops.lighter(edges, ImageOps.invert(edge_fade))
        # Leave fully white / black matte regions intact: they may represent
        # deliberate cutouts or blank space rather than stone/plaster pixels.
        luminance = base.convert('L')
        material_area = luminance.point(lambda v: 0 if (v <= 8 or v >= 251) else (255 if v <= 238 else (251 - v) * 20))
        keep = ImageChops.lighter(keep, ImageOps.invert(material_area))
        result = Image.composite(base, synthesized, keep)
        difference = ImageChops.difference(base, result)
        delta = sum(ImageStat.Stat(difference).mean) / 3
        if 'A' in img.getbands():
            result.putalpha(img.getchannel('A'))
        destination = Path(generated_file)
        tmp = destination.with_name(destination.stem + '.lab-reference-tmp.png')
        try:
            result.save(tmp)
            tmp.replace(destination)
        finally:
            tmp.unlink(missing_ok=True)
    return {"applied": True, "reason": f"fine material detail transferred ({stage})",
            "rgb_mean_delta": round(delta, 4), "strength": round(reference_gain, 4),
            "influence": influence, "stage": stage}


# ---------------------------------------------------------------------------
# Opt-in Texture Manager preview workflow. This cannot touch replacement files
# without an explicit Apply confirmation.
# ---------------------------------------------------------------------------

def prepare_working_surface(source_dump, current_output, dst):
    """Prepare a clean <=1024 long-edge input; do not create fake 4K pixels.

    Keep the native aspect ratio and an integer source-resolution multiplier,
    important for reliable replacement textures in Dolphin and other emulators.
    """
    from PIL import Image, ImageFilter
    source_size = validate_opaque_surface(source_dump, "Stone")
    validate_opaque_surface(current_output, "Stone")
    with Image.open(current_output) as inp:
        orig = inp.convert("RGB")
        factor = 1
        while (max(source_size) * (factor * 2) <= 1024
               and source_size[0] * (factor * 2) * source_size[1] * (factor * 2) <= MAX_REFINEMENT_PIXELS):
            factor *= 2
        target = (source_size[0] * factor, source_size[1] * factor)
        if factor < 2:
            raise ValueError("Lab needs a source texture small enough for at least 2x refinement within its 1024px safety cap")
        if orig.size != target:
            orig = orig.resize(target, Image.Resampling.LANCZOS)
        dst = Path(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        orig.save(dst)
    return target


def open_material_synthesis_lab(app, source_path, cfg, dump_folder, load_folder, profile_dir):
    """Open controlled Restore / Enhance comparison for one mapped texture."""
    from material_lab_ui import open_lab
    return open_lab(app, source_path, cfg, dump_folder, load_folder, profile_dir)
