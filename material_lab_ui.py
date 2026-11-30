"""Three-way Material Synthesis Lab UI; backend work never touches Tk."""
from pathlib import Path
import queue
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from PIL import Image, ImageTk
import material_synthesis_lab as lab
import material_comparison as comparison
from material_workflows import MODEL_PROFILES
from texture_repeat_preview import display_image


def open_lab(app, source_path, cfg, dump_folder, load_folder, profile_dir):
    import faithful_universal as universal
    fr = sys.modules[app.__class__.__module__]
    source = Path(source_path).resolve()
    source.relative_to(Path(dump_folder).resolve())
    output = fr.routed_output_path_for_input(source, dump_folder, load_folder, cfg)
    if not output.is_file():
        raise ValueError("Process this texture first to provide an existing output baseline")
    for path in (source, output):
        lab.validate_opaque_surface(path, "Stone")
    win = tk.Toplevel(app)
    win.title("Material Synthesis Lab - Restore / Enhance comparison")
    win.geometry("1240x860")
    win.minsize(1000, 760)
    level = tk.StringVar(value="Balanced")
    influence = tk.StringVar(value="Balanced")
    material = tk.StringVar(value="Stone")
    model = tk.StringVar(value='Installed Lightning')
    reference = tk.StringVar(value="")
    seed = tk.StringVar(value="42")
    selected = tk.StringVar(value="restore")
    reviewed = tk.BooleanVar(value=False)
    raw = tk.BooleanVar(value=False)
    actual = tk.BooleanVar(value=False)
    repeated = tk.BooleanVar(value=False)
    status = tk.StringVar(value="Ready. Generate both paths with the same reference, seed and resolution.")
    state = {"running": False, "result": None, "revision": 0}
    events = queue.Queue()
    photos = {}
    timers = set()
    def schedule(delay, callback):
        handle = [None]
        def run_callback():
            timers.discard(handle[0])
            callback()
        handle[0] = win.after(delay, run_callback)
        timers.add(handle[0])
        return handle[0]
    def destroyed(event):
        if event.widget is win:
            for handle in timers:
                win.after_cancel(handle)
            timers.clear()
    win.bind('<Destroy>', destroyed)
    ttk.Label(win, text=f"Material Synthesis Lab | {source.name}", font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=14, pady=10)
    description=tk.StringVar(value="Restore starts from the original dump. Enhance starts from current output. Both protect baseline detail and UV borders.")
    ttk.Label(win, textvariable=description,wraplength=1180).pack(anchor="w", padx=14)
    row = ttk.Frame(win)
    row.pack(fill="x", padx=14, pady=10)
    for label, var, values, width in (("Reconstruction Strength", level, lab.LAB_LEVELS, 10),
                                     ("Reference Influence", influence, lab.REFERENCE_LEVELS, 10),
                                     ("Material", material, lab.LAB_MATERIALS, 18)):
        ttk.Label(row, text=label).pack(side="left", padx=(0, 6))
        ttk.Combobox(row, textvariable=var, values=values, state="readonly", width=width).pack(side="left", padx=(0, 12))
    ttk.Label(row, text="Seed").pack(side="left")
    ttk.Entry(row, textvariable=seed, width=20).pack(side="left", padx=6)
    row = ttk.Frame(win)
    row.pack(fill="x", padx=14, pady=(0, 10))
    ttk.Label(row, text="Same material reference (optional)").pack(side="left", padx=(0, 8))
    ttk.Entry(row, textvariable=reference).pack(side="left", fill="x", expand=True)
    def browse():
        path = filedialog.askopenfilename(parent=win, title="Choose the stone/material reference used for both paths",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")])
        if path:
            reference.set(path)
    ttk.Button(row, text="Browse", command=browse).pack(side="left", padx=6)
    model_row = ttk.Frame(win)
    model_row.pack(fill='x', padx=14, pady=(0, 8))
    ttk.Label(model_row, text='Material workflow / model').pack(side='left', padx=(0, 8))
    ttk.Combobox(model_row, textvariable=model, values=tuple(MODEL_PROFILES), state='readonly', width=35).pack(side='left')
    ttk.Label(model_row, text='Original-dump structure guide + separate appearance input; quality model must be installed.').pack(side='left', padx=10)
    panels = ttk.Frame(win)
    panels.pack(fill="both", expand=True, padx=14)
    canvases, labels, titles = {}, {}, {}
    for col, (key, title) in enumerate((("baseline", "Baseline | current output"),
                                      ("restore", "Restore from Original Dump"),
                                      ("enhance", "Enhance Existing Output"))):
        panel = ttk.Frame(panels)
        panel.grid(row=0, column=col, sticky="nsew", padx=3)
        panels.columnconfigure(col, weight=1, uniform="preview")
        titles[key]=tk.StringVar(value=title)
        ttk.Label(panel, textvariable=titles[key], font=("Segoe UI", 10, "bold")).pack(pady=6)
        canvas = tk.Canvas(panel, bg="#101923", highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        canvases[key] = canvas
        labels[key] = tk.StringVar(value="Current replacement" if key == "baseline" else "Not generated")
        ttk.Label(panel, textvariable=labels[key], wraplength=365, justify="left").pack(fill="x", pady=6)
    panels.rowconfigure(0, weight=1)

    def render():
        result = state['result']
        for key, canvas in canvases.items():
            path = result['comparison_baseline'] if result and key == 'baseline' else output if key == 'baseline' else None
            if result and key != 'baseline':
                path = result['candidates'][key]['raw' if raw.get() else 'path']
                names=result.get('raw_titles',result.get('route_titles',comparison.ROUTES)) if raw.get() else result.get('route_titles',comparison.ROUTES)
                titles[key].set(names[key])
            canvas.delete('all')
            photos.pop(key,None)
            if not path:
                canvas.configure(scrollregion=(0,0,max(1,canvas.winfo_width()),max(1,canvas.winfo_height())))
                canvas.xview_moveto(0);canvas.yview_moveto(0)
                canvas.create_text(max(100, canvas.winfo_width()//2), 100, text="Generate comparison", fill="#b5c4d3")
                continue
            try:
                with Image.open(path) as im:
                    image = display_image(im,(max(1,canvas.winfo_width()-12),max(1,canvas.winfo_height()-12)),
                                          actual=actual.get(),repeated=repeated.get())
                photos[key] = ImageTk.PhotoImage(image, master=canvas)
                canvas.create_image(0, 0, image=photos[key], anchor="nw")
                canvas.configure(scrollregion=(0, 0, image.width, image.height))
                if repeated.get() and actual.get():
                    # Start at the join instead of making the user search for it.
                    canvas.xview_moveto(max(0,(image.width-canvas.winfo_width())/2/max(1,image.width)))
                    canvas.yview_moveto(max(0,(image.height-canvas.winfo_height())/2/max(1,image.height)))
                else:
                    canvas.xview_moveto(0); canvas.yview_moveto(0)
            except (OSError,ValueError) as exc:
                canvas.configure(scrollregion=(0,0,max(1,canvas.winfo_width()),max(1,canvas.winfo_height())))
                canvas.xview_moveto(0);canvas.yview_moveto(0)
                canvas.create_text(10,50,text=str(exc) if isinstance(exc,ValueError) else 'Preview unavailable',
                                   fill='white',anchor='nw',width=max(100,canvas.winfo_width()-20))

    # Identical pan coordinates on all three images in native-pixel view.
    def pan_start(event):
        for canvas in canvases.values():
            canvas.scan_mark(event.x, event.y)
    def pan_move(event):
        for canvas in canvases.values():
            canvas.scan_dragto(event.x, event.y, gain=1)
    resize_timer = [None]
    def resize(_):
        if resize_timer[0]:
            win.after_cancel(resize_timer[0])
        resize_timer[0] = schedule(150, render)
    for canvas in canvases.values():
        canvas.bind('<ButtonPress-1>', pan_start)
        canvas.bind('<B1-Motion>', pan_move)
        canvas.bind('<Configure>', resize)

    review_row = ttk.Frame(win)
    review_row.pack(fill="x", padx=14, pady=6)
    ttk.Checkbutton(review_row, text="100% comparison pixels (drag to pan all views)", variable=actual, command=render).pack(side="left")
    def raw_changed():
        reviewed.set(False)
        render()
        update_apply()
    ttk.Checkbutton(review_row, text="Raw AI proposals (diagnostic; cannot Apply)", variable=raw, command=raw_changed).pack(side="left", padx=16)
    ttk.Checkbutton(review_row,text='Repeat 2x2 (tiles)',variable=repeated,command=raw_changed).pack(side='left')
    choice_row = ttk.Frame(win)
    choice_row.pack(fill="x", padx=14)
    choices={}
    for key, title in comparison.ROUTES.items():
        choices[key]=ttk.Radiobutton(choice_row, text="Select " + title, variable=selected, value=key)
        choices[key].pack(side="left", padx=(0, 20))
    ttk.Checkbutton(win, text="I compared at 100%: selected candidate improves baseline, preserves fine detail, original style, carvings and mapping.",
                    variable=reviewed).pack(anchor="w", padx=14, pady=6)
    ttk.Label(win, text="Quality Gate uses conservative image measurements. Added grain alone does not prove recovered detail; visual review is required.",
              wraplength=1180).pack(anchor="w", padx=14)
    buttons = ttk.Frame(win)
    buttons.pack(fill="x", padx=14, pady=8)

    def busy():
        worker = getattr(app, 'worker_thread', None)
        return bool(worker and worker.is_alive())

    def blockers():
        if state['running'] or not state['result'] or raw.get() or busy():
            return ["Generate a comparison and stop other processing before Apply"]
        return comparison.apply_blockers(state['result'], selected.get(), source, output, reviewed=reviewed.get() and actual.get())

    def update_apply(*_):
        apply_button.configure(state="disabled" if blockers() else "normal")

    def invalidate(*_):
        state['revision'] += 1
        state['result'] = None
        reviewed.set(False)
        labels['baseline'].set('Current replacement')
        apply_button.configure(state="disabled")
        status.set("Settings changed. Generate both paths again; replacement unchanged.")
        description.set('Restore starts from the original dump. Enhance starts from current output. Both protect baseline detail and UV borders.')
        for key in ('restore', 'enhance'):
            labels[key].set('Not generated')
            titles[key].set(comparison.ROUTES[key])
            choices[key].configure(text='Select '+comparison.ROUTES[key])
        render()

    def generate(strong_detail=False,fruitful=False):
        if state['running']:
            return
        if busy():
            messagebox.showinfo("Material Synthesis Lab", "Stop the watcher/processing job before comparing.", parent=win)
            return
        try:
            seed_value = int(seed.get())
            if not 0 <= seed_value < 2**64:
                raise ValueError("Seed must be an unsigned 64-bit integer")
            params = dict(level=level.get(), influence=influence.get(), material=material.get(), seed=seed_value,
                          model_profile=model.get())
            ref = reference.get().strip()
            if ref and not strong_detail and not fruitful:
                lab.validate_opaque_surface(ref, material.get())
        except (ValueError, OSError) as exc:
            messagebox.showerror("Material Synthesis Lab", str(exc), parent=win)
            return
        if not comparison.JOB_LOCK.acquire(blocking=False):
            messagebox.showinfo('Material Synthesis Lab', 'Another Lab comparison is running. Wait for it to finish.', parent=win)
            return
        invalidate()
        revision = state['revision']
        state['running'] = True
        gen_button.configure(state='disabled')
        strong_button.configure(state='disabled')
        fruitful_button.configure(state='disabled')
        if fruitful:
            raw.set(False)
            selected.set('enhance')
        status.set('Generating Strong structure and native Fruitful material from the same original at 4x. Strength controls texture transfer; Lab model/reference choices are not used.' if fruitful else
            'Generating both Strong workflows with the same original and seed. Uses current Strong models; Lab strength, material, model and reference choices are not used. Preview only.' if strong_detail else
            "Generating restore, then enhance, with matching controls. Replacement unchanged.")

        def job():
            try:
                backend = universal.find_backend_profile(fr, cfg=cfg)
                if str(backend.get('type')) != 'comfyui':
                    raise RuntimeError("Material Synthesis Lab requires local ComfyUI")
                profile = fr.find_workflow_profile_exact('Strong Believer')
                if not profile:
                    raise RuntimeError("Strong Believer workflow not found")
                graph = fr.validate_comfy_api_workflow(profile['api_path'], profile.get('load_node', '1'),
                    profile.get('save_node', '4'), require_reachable=True)['workflow']
                def backend_run(workflow, staging, prefix, structure_guide):
                    temp = fr.run_comfy_image_workflow_to_file(
                        str(backend.get('api_url') or cfg.get('comfy_url') or 'http://127.0.0.1:8188'),
                        workflow, staging, '1', '4', prefix, int(cfg.get('timeout_seconds', 900)),
                        str(backend.get('start_file') or ''), auxiliary_images={'13': structure_guide} if structure_guide else None)
                    # Release Comfy output bookkeeping; compare owns local temp cleanup.
                    fr.finalize_comfy_temp_output(temp, delete=bool(cfg.get('auto_delete_comfy_outputs_after_save', False)))
                    return temp
                if fruitful:
                    result=comparison.compare_fruitful(source,output,Path(profile_dir)/'material_synthesis_lab',graph,backend_run,seed=seed_value,level=params['level'])
                elif strong_detail:
                    result=comparison.compare_strong(source,output,Path(profile_dir)/'material_synthesis_lab',graph,backend_run,seed=seed_value)
                else:
                    result = comparison.compare(source, output, ref, Path(profile_dir) / 'material_synthesis_lab',
                        graph, backend_run, **params)
                events.put(('done', revision, result))
            except Exception as exc:
                events.put(('error', revision, str(exc)))
            finally:
                comparison.JOB_LOCK.release()
        threading.Thread(target=job, daemon=True, name='FaithfulMaterialComparison').start()

    def apply():
        reasons = blockers()
        if reasons:
            messagebox.showwarning('Quality Gate: keep baseline', '\n'.join(reasons), parent=win)
            update_apply()
            return
        if not messagebox.askyesno('Apply reviewed candidate',
                'Replace current output with ' + state['result'].get('route_titles',comparison.ROUTES)[selected.get()] + '?\nPrevious output will be backed up; original dump is preserved.', parent=win):
            return
        try:
            reasons = blockers()  # The confirmation dialog can outlive file changes.
            if reasons:
                raise ValueError('\n'.join(reasons))
            backup = comparison.apply_candidate(state['result'], selected.get(), source, output,
                Path(profile_dir) / 'material_synthesis_lab' / 'backups', fr.atomic_copy_file,
                reviewed=reviewed.get() and actual.get())
            app.log(f'Material comparison APPLY: {selected.get()} -> {output}; backup={backup}')
            invalidate()
            status.set('Applied reviewed candidate. Backup: ' + str(backup))
        except Exception as exc:
            messagebox.showerror('Apply failed', str(exc), parent=win)
            update_apply()

    gen_button = ttk.Button(buttons, text='Generate 3-way comparison', command=generate)
    gen_button.pack(side='left', padx=(0, 12))
    strong_button=ttk.Button(buttons,text='Compare Strong detail (preview)',command=lambda:generate(True))
    strong_button.pack(side='left',padx=(0,12))
    fruitful_button=ttk.Button(buttons,text='Blend Fruitful material',command=lambda:generate(fruitful=True))
    fruitful_button.pack(side='left',padx=(0,12))
    apply_button = ttk.Button(buttons, text='Apply selected candidate', command=apply, state='disabled')
    apply_button.pack(side='left')
    ttk.Button(buttons, text='Close', command=win.destroy).pack(side='right')
    ttk.Label(win, textvariable=status, wraplength=1180, justify='left').pack(fill='x', padx=14, pady=(0, 12))
    for var in (level, influence, material, reference, seed, model):
        var.trace_add('write', invalidate)
    def selection_changed(*_):
        reviewed.set(False)
        update_apply()
    selected.trace_add('write', selection_changed)
    reviewed.trace_add('write', update_apply)
    actual.trace_add('write', update_apply)

    def poll():
        if not win.winfo_exists():
            return
        try:
            kind, revision, data = events.get_nowait()
            state['running'] = False
            gen_button.configure(state='normal')
            strong_button.configure(state='normal')
            fruitful_button.configure(state='normal')
            if revision != state['revision']:
                status.set('Settings changed during generation. Results discarded; generate again.')
            elif kind == 'error':
                status.set('Comparison failed; replacement unchanged: ' + data)
                messagebox.showerror('Material Synthesis Lab', data, parent=win)
            else:
                state['result'] = data
                if data.get('comparison_kind')=='fruitful_hybrid':
                    description.set('Current output / Fruitful material donor / Strong + Fruitful. Original geometry and colors come from Strong; fine material transfer is selective. Raw view shows the Strong base on the right.')
                elif data.get('experimental'):
                    description.set('Current output / regenerated Strong / tone-only Strong. Same original, seed and native 4x comparison. Experimental: Apply is blocked.')
                labels['baseline'].set(f"Native output: {data['native_size'][0]} x {data['native_size'][1]}\n"
                    + (f"Comparison uses {data['target'][0]} x {data['target'][1]}. Preview only: dimensions differ from native output."
                       if data['preview_only'] else 'Native resolution retained for comparison and Apply.'))
                for key in comparison.ROUTES:
                    title=data.get('route_titles',comparison.ROUTES)[key]
                    titles[key].set(title)
                    choices[key].configure(text='Select '+title)
                    metrics = data['candidates'][key]['metrics']
                    labels[key].set(f"Quality Gate: {metrics['recommendation']}\nFine-detail gain: {metrics['fine_detail_gain']:+.3f}\n"
                        + ('; '.join(metrics['warnings']) or 'Measurements passed; visual review required'))
                status.set(f"Comparison ready: {data['target'][0]} x {data['target'][1]}, seed {data['seed']}. "
                           + ('Native Fruitful donor; Strength controls blend only. Lab model/reference choices are not used. ' if data.get('comparison_kind')=='fruitful_hybrid' else
                              'Current Strong models; Lab material/reference choices are not used. ' if data.get('experimental') else
                              'Same reference for both paths. ' if 'reference' in data['inputs'] else 'No reference supplied. ')
                           + ('PREVIEW ONLY: comparison/native dimensions differ. ' if data['preview_only'] else '')
                           + ('EXPERIMENTAL STRONG: Apply is blocked. ' if data.get('experimental') else '')
                           + 'Report: ' + str(Path(data['directory']) / 'comparison.json'))
                app.log('Material comparison report: ' + data['directory'])
                render()
        except queue.Empty:
            pass
        update_apply()  # File freshness and watcher status can change externally.
        schedule(750, poll)
    schedule(200, render)
    schedule(750, poll)
    return win
