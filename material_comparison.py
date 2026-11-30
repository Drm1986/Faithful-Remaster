"""Controlled, non-destructive Lab comparison and fail-closed Apply guard."""
from pathlib import Path
import copy
import hashlib
import json
import math
import shutil
import uuid
import threading

from PIL import Image
import material_synthesis_lab as lab
import material_synthesis_v2 as v2
from material_workflows import MODEL_PROFILES

ROUTES = {"restore": "Restore from Original Dump", "enhance": "Enhance Existing Output"}
JOB_LOCK = threading.Lock()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compare_fruitful(source,output,directory,graph,run_backend,*,seed=42,level='Balanced'):
    """Existing Load / native Fruitful donor / Strong-based material hybrid."""
    import fruitful_material
    import faithful_universal
    import texture_core,texture_fidelity
    if isinstance(seed,bool) or not isinstance(seed,int) or not 0<=seed<2**64:raise ValueError('Invalid seed')
    if level not in lab.LAB_LEVELS:raise ValueError('Invalid strength')
    source,output=Path(source),Path(output)
    if source.resolve()==output.resolve():raise ValueError('Original dump cannot be the replacement')
    size=lab.validate_opaque_surface(source,'Stone');native=lab.validate_opaque_surface(output,'Stone')
    if min(size)<32 or texture_core.transparency_info(source)['effect_safe']:
        raise ValueError('Keep tiny textures and effects on their existing protected routes')
    if native[0]%size[0] or native[1]%size[1] or native[0]//size[0]!=native[1]//size[1]:raise ValueError('Replacement scale/aspect mismatch')
    target=(size[0]*4,size[1]*4)
    if max(target)>1024 or target[0]*target[1]>lab.MAX_REFINEMENT_PIXELS:raise ValueError('Hybrid preview exceeds native 4x Lab cap')
    run=Path(directory)/uuid.uuid4().hex;run.mkdir(parents=True,exist_ok=False);inputs={}
    for name,path in (('source',source),('baseline',output)):
        before=digest(path);snap=run/(name+'.png');shutil.copyfile(path,snap)
        if digest(snap)!=before or digest(path)!=before:raise ValueError('Input changed; retry')
        inputs[name]=dict(path=str(snap),sha256=before,original=str(path.resolve()))
    working=run/'baseline_comparison.png'
    with Image.open(inputs['baseline']['path']) as im:im.resize(target,Image.Resampling.LANCZOS).save(working)
    strong=copy.deepcopy(graph);strong['6']['inputs']['seed']=seed
    profile=dict(api_path=str(Path(__file__).parent/'workflows/Faithful_RGB_Workflow_API_Fruitful_Seed.json'),save_node='4')
    donor=faithful_universal.fruitful_rgb_only_workflow(profile)
    # Official SeedVR2 has its seed on the upscaler, not a KSampler.
    for node in donor.values():
        if node['class_type'] in ('KSampler', 'SeedVR2VideoUpscaler'):
            node['inputs']['seed']=seed
    protected={source.resolve(),output.resolve(),*(Path(v['path']).resolve() for v in inputs.values())}
    for name,workflow in (('strong_base',strong),('fruitful_raw',donor)):
        temporary=None
        try:
            temporary=Path(run_backend(workflow,Path(inputs['source']['path']),'faithful_lab/'+run.name+'_'+name,None))
            lab.validate_opaque_surface(temporary,'Stone')
            with Image.open(temporary) as im:
                if im.size!=target:raise ValueError('Backend changed native 4x dimensions')
            shutil.copyfile(temporary,run/(name+'.png'))
        finally:
            if temporary is not None and temporary.resolve() not in protected:temporary.unlink(missing_ok=True)
    hybrid=run/'fruitful_hybrid.png'
    mask=fruitful_material.synthesize(run/'strong_base.png',run/'fruitful_raw.png',inputs['source']['path'],hybrid,level=level)
    mask.save(run/'material_mask.png')
    result=dict(directory=str(run),inputs=inputs,target=target,native_size=native,comparison_baseline=str(working),
        preview_only=target!=native,comparison_kind='fruitful_hybrid',seed=seed,level=level,
        route_titles={'restore':'Fruitful Seed material donor','enhance':'Strong + Fruitful material'},
        raw_titles={'restore':'Fruitful Seed raw','enhance':'Regenerated Strong structure base'},candidates={})
    for route,path,raw in (('restore',run/'fruitful_raw.png',run/'fruitful_raw.png'),('enhance',hybrid,run/'strong_base.png')):
        metrics=fruitful_material.assess(working,path,inputs['source']['path'],mask if route=='enhance' else None)
        evidence=texture_fidelity.assess(inputs['source']['path'],path,strict=True)
        if not evidence['passed']:metrics['warnings'].append('Source-detail consistency floor failed');metrics['recommendation']='Keep baseline'
        result['candidates'][route]=dict(path=str(path),raw=str(raw),sha256=digest(path),metrics=metrics,
            source_detail=evidence,diagnostic_only=route=='restore')
    (run/'comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


def compare_strong(source, output, directory, graph, run_backend, *, seed=42):
    """Current Load / regenerated Strong / tone-only Strong; always preview-only."""
    from PIL import ImageChops, ImageStat
    import strong_frequency_merge
    import texture_fidelity
    if isinstance(seed,bool) or not isinstance(seed,int) or not 0<=seed<2**64:
        raise ValueError('Seed must be an unsigned 64-bit integer')
    source,output=Path(source),Path(output)
    if source.resolve()==output.resolve():raise ValueError('Original dump cannot be the replacement')
    size=lab.validate_opaque_surface(source,'Stone');native=lab.validate_opaque_surface(output,'Stone')
    if native[0]%size[0] or native[1]%size[1] or native[0]//size[0]!=native[1]//size[1]:
        raise ValueError('Replacement must preserve original aspect and integer scale')
    target=(size[0]*4,size[1]*4)
    if max(target)>1024 or target[0]*target[1]>lab.MAX_REFINEMENT_PIXELS:
        raise ValueError('Strong detail preview supports native 4x outputs up to 1024 pixels per side')
    run=Path(directory)/uuid.uuid4().hex;run.mkdir(parents=True,exist_ok=False)
    inputs={}
    for name,path in (('source',source),('baseline',output)):
        before=digest(path);snapshot=run/(name+'.png');shutil.copyfile(path,snapshot)
        if digest(snapshot)!=before or digest(path)!=before:raise ValueError('Input changed; retry comparison')
        inputs[name]=dict(path=str(snapshot),sha256=before,original=str(path.resolve()))
    baseline=run/'baseline_comparison.png'
    with Image.open(inputs['baseline']['path']) as im:im.resize(target,Image.Resampling.LANCZOS).save(baseline)
    base_graph=copy.deepcopy(graph);base_graph['6']['inputs']['seed']=seed
    result=dict(directory=str(run),inputs=inputs,target=target,native_size=native,comparison_baseline=str(baseline),
        preview_only=target!=native,experimental=True,comparison_kind='strong_detail',seed=seed,
        route_titles={'restore':'Strong current (regenerated)','enhance':'Strong with tone-only cleanup'},candidates={})
    protected={source.resolve(),output.resolve(),*(Path(v['path']).resolve() for v in inputs.values())}
    for route,workflow in (('restore',base_graph),('enhance',strong_frequency_merge.build_graph(base_graph=base_graph))):
        temporary=None
        try:
            temporary=Path(run_backend(copy.deepcopy(workflow),Path(inputs['source']['path']),
                'faithful_lab/'+run.name+'_'+route,None))
            lab.validate_opaque_surface(temporary,'Stone')
            with Image.open(temporary) as im:
                if im.size!=target:raise ValueError('Backend changed comparison dimensions')
            candidate=run/(route+'.png');shutil.copyfile(temporary,candidate)
            with Image.open(baseline) as b,Image.open(candidate) as c,Image.open(inputs['source']['path']) as s:
                b=b.convert('RGB');c=c.convert('RGB');s=s.convert('RGB')
                metrics=v2._metrics(b,c,c,Image.new('L',target,255))
                worst=0.0
                for y in range(0,b.height,64):
                    for x in range(0,b.width,64):
                        box=(x,y,min(x+64,b.width),min(y+64,b.height))
                        before=v2._hf_energy(b.crop(box));after=v2._hf_energy(c.crop(box))
                        if before>0.5 and after<before-max(0.02,before*.01):worst=max(worst,before-after)
                metrics['worst_local_detail_loss']=round(worst,4)
                metrics['original_fidelity_delta']=round(v2._mean_diff(c.resize(s.size,Image.Resampling.BOX),s)-v2._mean_diff(b.resize(s.size,Image.Resampling.BOX),s),4)
            evidence=texture_fidelity.assess(inputs['source']['path'],candidate,strict=True)
            metrics['warnings'].append('Experimental Strong comparison: preview only')
            if worst:metrics['warnings'].append('Local fine-detail regression')
            if not evidence['passed']:metrics['warnings'].append('Source-detail consistency floor failed')
            metrics['recommendation']='Keep baseline'
            result['candidates'][route]=dict(path=str(candidate),raw=str(candidate),sha256=digest(candidate),metrics=metrics,source_detail=evidence)
        finally:
            if temporary is not None and temporary.resolve() not in protected:temporary.unlink(missing_ok=True)
    (run/'comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


def compare(source, output, reference, directory, graph, run_backend, *,
            level="Balanced", influence="Balanced", material="Stone", seed=42,
            model_profile='Installed Lightning'):
    """run_backend(graph, input_path, prefix) returns a temporary PNG path.

    Every input is snapshotted. Both routes use the same model, graph, seed,
    reference and comparison dimensions. Nothing writes to output. Baselines
    above the processing cap permit preview only and can never be applied.
    """
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed < 2**64:
        raise ValueError("Seed must be an integer from 0 to 18446744073709551615")
    source, output = Path(source), Path(output)
    if source.resolve() == output.resolve():
        raise ValueError('Dump and replacement paths must be different; original dumps cannot be replaced')
    source_size = lab.validate_opaque_surface(source, material)
    native_size = lab.validate_opaque_surface(output, material)
    if (native_size[0] % source_size[0] or native_size[1] % source_size[1]
            or native_size[0] // source_size[0] != native_size[1] // source_size[1]):
        raise ValueError("Replacement must use the original aspect and integer texture scale")
    factor = native_size[0] // source_size[0]
    while factor > 0 and (max(source_size)*factor > 1024 or
                         source_size[0]*source_size[1]*factor*factor > lab.MAX_REFINEMENT_PIXELS):
        factor -= 1
    if not factor:
        raise ValueError("Original dump exceeds the Lab processing cap")
    target = (source_size[0]*factor, source_size[1]*factor)
    if model_profile not in MODEL_PROFILES:
        raise ValueError('Unsupported material model profile')
    graph = copy.deepcopy(graph)
    graph['11']['inputs']['ckpt_name'] = MODEL_PROFILES[model_profile]
    refinement = lab.build_refinement_graph(graph, level, material)
    refinement["6"]["inputs"]["seed"] = seed
    if influence not in lab.REFERENCE_LEVELS:
        raise ValueError("Invalid reference influence")
    run = Path(directory) / uuid.uuid4().hex
    run.mkdir(parents=True, exist_ok=False)
    inputs = {}
    for name, path in (("source", source), ("baseline", output), ("reference", reference)):
        if not path:
            continue
        before = digest(path)
        snapshot = run / (name + ".png")
        shutil.copyfile(path, snapshot)
        if digest(snapshot) != before or digest(path) != before:
            raise ValueError("Input changed while taking comparison snapshot; retry")
        snapshot_size = lab.validate_opaque_surface(snapshot, material)
        expected = {'source': source_size, 'baseline': native_size}.get(name)
        if expected and snapshot_size != expected:
            raise ValueError('Input dimensions changed during snapshot; retry')
        inputs[name] = {"path": str(snapshot), "sha256": before, "original": str(Path(path).resolve())}
    working_baseline = run / 'baseline_comparison.png'
    with Image.open(inputs['baseline']['path']) as image:
        image.resize(target, Image.Resampling.LANCZOS).save(working_baseline)
    structure_guide = run / 'original_structure.png'
    with Image.open(inputs['source']['path']) as image:
        image.convert('RGB').resize(target, Image.Resampling.LANCZOS).save(structure_guide)
    result = {"directory": str(run), "inputs": inputs, "target": target,
              "native_size": native_size, "comparison_baseline": str(working_baseline),
              "preview_only": target != native_size,
              "structure_guide_sha256": digest(structure_guide),
              "seed": seed, "level": level, "influence": influence, "material": material,
              "model_profile": model_profile,
              "graph_sha256": hashlib.sha256(json.dumps(refinement, sort_keys=True).encode()).hexdigest(),
              "candidates": {}}
    for route, start in (("restore", "source"), ("enhance", "baseline")):
        staging = run / (route + "_input.png")
        with Image.open(inputs[start]["path"]) as im:
            im.convert("RGB").resize(target, Image.Resampling.LANCZOS).save(staging)
        raw = run / (route + "_raw.png")
        temporary = None
        try:
            if "reference" in inputs:
                lab.inject_reference_microdetail(staging, inputs["reference"]["path"],
                    level=level, material=material, influence=influence, stage="pre")
            temporary = Path(run_backend(copy.deepcopy(refinement), staging, "faithful_lab/" + run.name + "_" + route, structure_guide))
            lab.validate_opaque_surface(temporary, material)
            with Image.open(temporary) as im:
                if im.size != target:
                    raise ValueError("Backend changed comparison dimensions")
            shutil.copyfile(temporary, raw)
            if "reference" in inputs:
                lab.inject_reference_microdetail(raw, inputs["reference"]["path"],
                    level=level, material=material, influence=influence, stage="post")
            candidate = run / (route + "_selective.png")
            metrics = v2.synthesize_selective_preview(working_baseline, raw,
                candidate, original_path=inputs["source"]["path"], level=level)
            result["candidates"][route] = {"path": str(candidate), "raw": str(raw),
                "sha256": digest(candidate), "metrics": metrics}
        finally:
            if temporary is not None and temporary.resolve() not in (source.resolve(), output.resolve(), staging.resolve()):
                temporary.unlink(missing_ok=True)
    (run / "comparison.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def apply_blockers(result, route, source, output, *, reviewed=False):
    """Recheck bytes and metrics at click/commit time, never trust button state."""
    reasons = []
    try:
        if result.get('experimental') or result.get('comparison_kind')=='strong_detail':
            reasons.append('Experimental Strong comparison is preview-only; keep baseline')
        if Path(source).resolve() == Path(output).resolve():
            reasons.append('Original dump cannot be an Apply destination')
        if result.get('preview_only'):
            reasons.append('Preview resolution differs from native baseline; keep native output')
        candidate = result["candidates"][route]
        if candidate.get('diagnostic_only'):reasons.append('Raw material donor is diagnostic only; select the hybrid')
        if result.get('comparison_kind')=='fruitful_hybrid':
            if candidate.get('source_detail',{}).get('passed') is not True:reasons.append('Source-detail consistency floor failed')
            if candidate.get('metrics',{}).get('boundary_exact') is not True:reasons.append('Replacement boundary must remain unchanged')
        metrics = candidate["metrics"]
        required = ("fine_detail_gain", "low_frequency_shift", "changed_rgb_mean", "safe_region_coverage_percent",
                    "worst_local_detail_loss", "original_fidelity_delta")
        if any(not math.isfinite(float(metrics[k])) for k in required):
            reasons.append("Missing or invalid Quality Gate evidence")
        if (metrics.get("warnings") or metrics.get("recommendation") != "Review visually"
                or metrics["fine_detail_gain"] < 0.15 or metrics['worst_local_detail_loss'] > 0
                or metrics['original_fidelity_delta'] > 0.25):
            reasons.append("Quality Gate: keep baseline")
        for name, path in (("source", source), ("baseline", output)):
            if digest(path) != result["inputs"][name]["sha256"]:
                reasons.append(name + " changed; regenerate comparison")
        if digest(candidate["path"]) != candidate["sha256"]:
            reasons.append("Candidate changed; regenerate comparison")
        with Image.open(output) as b, Image.open(candidate["path"]) as c:
            if b.size != c.size or tuple(result["target"]) != c.size:
                reasons.append("Resolution changed")
        if not reviewed:
            reasons.append("Confirm visual improvement, original style and fine-detail preservation")
    except (KeyError, TypeError, ValueError, OSError):
        reasons.append("Comparison evidence missing or unreadable; regenerate")
    return reasons


def apply_candidate(result, route, source, output, backup_dir, atomic_copy, *, reviewed=False):
    """The only commit path: strict gate, unique backup, final freshness check."""
    reasons = apply_blockers(result, route, source, output, reviewed=reviewed)
    if reasons:
        raise ValueError('; '.join(reasons))
    backup = Path(backup_dir) / (uuid.uuid4().hex + '_' + Path(output).name)
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(output, backup)
    if digest(backup) != result['inputs']['baseline']['sha256']:
        raise ValueError('Baseline changed during backup; output was not replaced')
    reasons = apply_blockers(result, route, source, output, reviewed=reviewed)
    if reasons:
        raise ValueError('; '.join(reasons))
    atomic_copy(result['candidates'][route]['path'], output)
    return backup
