"""Real Tk widget lifecycle tests, with the expensive inference service replaced."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import time
import gc
import tkinter as tk
import unittest
from unittest.mock import patch
from tkinter import ttk

from PIL import Image
import faithful_universal as universal
import material_lab_ui
import material_comparison


class LabApp(tk.Tk):
    worker_thread = None

    def log(self, message):
        pass


class LabUITests(unittest.TestCase):
    def setUp(self):
        gc.collect()  # Release previous Tk cycles on the main thread before inference.
        folder = Path('tests/.tmp').resolve()
        folder.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=folder)
        assert Path(self.tmp.name).resolve().is_relative_to(folder)
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.source, self.output = self.folder/'dump.png', self.folder/'output.png'
        Image.new('RGB', (32, 32), (100, 90, 80)).save(self.source)
        Image.new('RGB', (128, 128), (110, 95, 85)).save(self.output)
        self.app = LabApp()
        self.app.withdraw()
        self.addCleanup(self.app.destroy)
        module = sys.modules[__name__]
        graph = json.loads(Path('workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').read_text())
        def backend(*args, **kwargs):
            dest = self.folder/'backend.png'
            if (('2' in args[1] and args[1]['2']['class_type']=='ImageUpscaleWithModel')
                    or args[1].get('7',{}).get('class_type')=='UNETLoader'
                    or args[1].get('11',{}).get('class_type')=='SeedVR2VideoUpscaler'):
                with Image.open(args[2]) as im:im.resize((im.width*4,im.height*4)).save(dest)
            else:shutil.copyfile(args[2], dest)
            return dest
        patches = [
            patch.object(module, 'routed_output_path_for_input', return_value=self.output, create=True),
            patch.object(module, 'find_workflow_profile_exact', return_value={'api_path': 'fixture'}, create=True),
            patch.object(module, 'validate_comfy_api_workflow', return_value={'workflow': graph}, create=True),
            patch.object(module, 'run_comfy_image_workflow_to_file', side_effect=backend, create=True),
            patch.object(module, 'finalize_comfy_temp_output', create=True),
            patch.object(universal, 'find_backend_profile', return_value={'type': 'comfyui'}),
            patch.object(material_lab_ui.messagebox, 'showerror'),
            patch.object(material_lab_ui.messagebox, 'showinfo'),
        ]
        for item in patches:
            item.start()
            self.addCleanup(item.stop)
        self.window = material_lab_ui.open_lab(self.app, self.source, {}, self.folder, self.folder, self.folder)
        self.widgets = []
        def collect(widget):
            self.widgets.append(widget)
            for child in widget.winfo_children():
                collect(child)
        collect(self.window)
        self.pump(0.3)
        self.addCleanup(self.finish)

    def finish(self):
        deadline = time.monotonic() + 8
        while material_comparison.JOB_LOCK.locked() and time.monotonic() < deadline:
            self.pump(0.1)
        if self.window.winfo_exists():
            self.window.destroy()
        gc.collect()

    def wait_generation(self):
        deadline = time.monotonic() + 8
        while self.button('Generate 3-way comparison').instate(['disabled']) and time.monotonic() < deadline:
            self.pump(0.1)

    def pump(self, duration):
        end = time.monotonic() + duration
        while time.monotonic() < end:
            self.app.update()
            time.sleep(0.01)

    def button(self, text):
        return next(w for w in self.widgets if isinstance(w, ttk.Button) and w.cget('text') == text)

    def test_three_canvases_balanced_defaults_and_generation(self):
        self.assertEqual(len([w for w in self.widgets if isinstance(w, tk.Canvas)]), 3)
        choices = [w.get() for w in self.widgets if isinstance(w, ttk.Combobox)]
        self.assertEqual(choices, ['Balanced', 'Balanced', 'Stone', 'Installed Lightning'])
        apply = self.button('Apply selected candidate')
        self.assertTrue(apply.instate(['disabled']))
        self.button('Generate 3-way comparison').invoke()
        self.wait_generation()
        self.assertTrue(apply.instate(['disabled']))  # No measurable improvement.
        self.assertFalse(self.button('Generate 3-way comparison').instate(['disabled']))
        self.assertEqual(len(list(self.folder.glob('material_synthesis_lab/*/comparison.json'))), 1)
        for canvas in [w for w in self.widgets if isinstance(w, tk.Canvas)]:
            self.assertTrue(canvas.find_all())
        self.assertLess(apply.winfo_rooty() + apply.winfo_height(), self.window.winfo_rooty() + self.window.winfo_height())

    def test_setting_change_during_generation_discards_results(self):
        self.button('Generate 3-way comparison').invoke()
        combo = next(w for w in self.widgets if isinstance(w, ttk.Combobox))
        combo.set('Rich')
        self.wait_generation()
        self.assertTrue(self.button('Apply selected candidate').instate(['disabled']))
        labels = [str(w.cget('text')) for w in self.widgets if isinstance(w, ttk.Label)]
        self.assertTrue(any('Results discarded' in text for text in labels))

    def test_strong_comparison_is_available_and_apply_stays_disabled(self):
        self.button('Compare Strong detail (preview)').invoke()
        self.wait_generation()
        self.assertFalse(self.button('Compare Strong detail (preview)').instate(['disabled']))
        self.assertTrue(self.button('Apply selected candidate').instate(['disabled']))

        report=next(self.folder.glob('material_synthesis_lab/*/comparison.json'))
        self.assertEqual(json.loads(report.read_text())['comparison_kind'],'strong_detail')
        for widget in self.widgets:
            if isinstance(widget,ttk.Checkbutton) and ('100% comparison' in widget.cget('text') or widget.cget('text').startswith('I compared')):
                widget.invoke()
        self.assertTrue(self.button('Apply selected candidate').instate(['disabled']))

    def test_fruitful_blend_runs_and_raw_donor_cannot_apply(self):
        self.button('Blend Fruitful material').invoke();self.wait_generation()
        self.assertFalse(self.button('Blend Fruitful material').instate(['disabled']))
        report=next(self.folder.glob('material_synthesis_lab/*/comparison.json'))
        data=json.loads(report.read_text());self.assertEqual(data['comparison_kind'],'fruitful_hybrid')
        self.assertTrue(data['candidates']['restore']['diagnostic_only'])
        self.assertTrue(self.button('Apply selected candidate').instate(['disabled']))

    def test_close_during_inference_is_safe(self):
        self.button('Generate 3-way comparison').invoke()
        self.window.destroy()
        self.pump(1.1)

    def test_repeat_view_does_not_regenerate_or_change_evidence(self):
        self.button('Compare Strong detail (preview)').invoke();self.wait_generation()
        report=next(self.folder.glob('material_synthesis_lab/*/comparison.json'))
        before=report.read_bytes();source=self.source.read_bytes();output=self.output.read_bytes()
        module=sys.modules[__name__]
        repeat=next(w for w in self.widgets if isinstance(w,ttk.Checkbutton) and w.cget('text')=='Repeat 2x2 (tiles)')
        actual=next(w for w in self.widgets if isinstance(w,ttk.Checkbutton) and w.cget('text').startswith('100% comparison'))
        review=next(w for w in self.widgets if isinstance(w,ttk.Checkbutton) and w.cget('text').startswith('I compared'))
        actual.invoke();review.invoke()
        self.assertTrue(review.instate(['selected']))
        with patch.object(module,'run_comfy_image_workflow_to_file',side_effect=AssertionError('View must not infer')):
            repeat.invoke();self.pump(.1)
            self.assertFalse(review.instate(['selected']))
            for canvas in (w for w in self.widgets if isinstance(w,tk.Canvas)):
                self.assertEqual(tuple(map(float,self.app.tk.splitlist(canvas.cget('scrollregion')))),(0,0,256,256))
            repeat.invoke();self.pump(.1)
        self.assertEqual(report.read_bytes(),before)
        self.assertEqual(self.source.read_bytes(),source);self.assertEqual(self.output.read_bytes(),output)
        self.assertTrue(self.button('Apply selected candidate').instate(['disabled']))

    def test_oversize_repeat_message_is_visible_after_panning(self):
        Image.new('RGB',(2049,2049),(100,90,80)).save(self.output)
        actual=next(w for w in self.widgets if isinstance(w,ttk.Checkbutton) and w.cget('text').startswith('100% comparison'))
        repeat=next(w for w in self.widgets if isinstance(w,ttk.Checkbutton) and w.cget('text')=='Repeat 2x2 (tiles)')
        actual.invoke();self.pump(.1)
        canvas=next(w for w in self.widgets if isinstance(w,tk.Canvas))
        canvas.xview_moveto(.5);canvas.yview_moveto(.5)
        repeat.invoke();self.pump(.1)
        self.assertAlmostEqual(canvas.canvasx(0),0,delta=1)
        self.assertAlmostEqual(canvas.canvasy(0),0,delta=1)
        texts=[canvas.itemcget(i,'text') for i in canvas.find_all() if canvas.type(i)=='text']
        self.assertTrue(any('too large' in text for text in texts))
        self.assertTrue(self.button('Apply selected candidate').instate(['disabled']))


if __name__ == '__main__':
    unittest.main()
