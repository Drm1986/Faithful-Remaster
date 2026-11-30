"""Bundled profile discovery, real UI selection and graph routing checks."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image

os.environ['APPDATA']=str(Path('validation/local-only/core-test-runtime').resolve())
import faithful_remaster as fr
import faithful_universal as universal
from seedvr2_zero_noise import build_graph


class FruitfulProfileTests(unittest.TestCase):
    def test_third_mode_registration_alias_and_override_roundtrip(self):
        self.assertEqual(tuple(fr.workflow_profile_names()[:3]),fr.BUILTIN_WORKFLOW_PROFILE_NAMES)
        for alias in ('Fruitful Seed','fruitful_seed'):
            self.assertEqual(fr.normalize_faithfulness_preset(alias),'Fruitful Seed')
        profile=fr.find_workflow_profile_exact('fruitful_seed')
        self.assertEqual(profile['alpha_policy'],'workflow')
        self.assertFalse(profile['native_size_only'])
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as directory:
            fr.save_texture_preset_overrides(Path(directory),{'star.png':'fruitful_seed'})
            self.assertEqual(fr.load_texture_preset_overrides(Path(directory))['star.png'],'fruitful_seed')

    def test_bundled_graph_is_official_zero_noise_auto4x(self):
        graph=json.loads(Path('workflows/Faithful_RGB_Workflow_API_Fruitful_Seed.json').read_text())
        expected=build_graph()
        for node in expected:
            self.assertEqual(graph[node]['class_type'],expected[node]['class_type'])
            for key,value in expected[node]['inputs'].items():
                if key!='filename_prefix':self.assertEqual(graph[node]['inputs'][key],value)
        self.assertEqual([k for k,v in graph.items() if v['class_type']=='SaveImage'],['4'])
        rgb=universal.fruitful_rgb_only_workflow(fr.find_workflow_profile_exact('Fruitful Seed'))
        self.assertEqual(rgb['11']['class_type'],'SeedVR2VideoUpscaler')
        self.assertEqual(rgb['11']['inputs']['input_noise_scale'],0)
        self.assertEqual(rgb['11']['inputs']['latent_noise_scale'],0)
        self.assertEqual(rgb['11']['inputs']['resolution'],['41',1])
        self.assertNotIn('32',rgb)

    def test_actual_app_selects_and_collects_third_profile(self):
        artwork=patch.object(universal,'_refresh_artwork_views')
        artwork.start();self.addCleanup(artwork.stop)
        app=fr.V11App()
        app.withdraw()
        try:
            self.assertIn('Fruitful Seed',app.dashboard_mode_cards)
            self.assertIn('Fruitful Seed',app.profile_mode_cards)
            self.assertFalse(app.size_routing_enabled_var.get())
            app.size_routing_enabled_var.set(True)
            app.size_routing_threshold_var.set('32')
            app.size_routing_fallback_var.set('Clean Heart')
            collected=app.collect()
            self.assertTrue(collected['size_routing_enabled'])
            self.assertEqual(collected['size_routing_threshold'],32)
            self.assertEqual(collected['size_routing_fallback'],'Clean Heart')
            record=app.profile_record_from_ui()
            self.assertEqual(record['settings']['size_routing_threshold'],32)
            self.assertTrue(record['settings']['size_routing_enabled'])
            import texture_routing
            texture_routing.load(app,dict(size_routing_enabled=False,size_routing_threshold=128,size_routing_fallback='Strong Believer'))
            self.assertFalse(app.size_routing_enabled_var.get())
            self.assertEqual(app.size_routing_threshold_var.get(),'128')
            app._select_dashboard_mode('Fruitful Seed')
            self.assertEqual(app.collect()['faithfulness_preset'],'Fruitful Seed')
            self.assertEqual(str(app.dashboard_resolution_combo.cget('state')),'readonly')
            self.assertEqual(app.output_resolution_var.get(),'Workflow native (4x)')
            self.assertIn('6x',app.dashboard_resolution_combo.cget('values'))
            self.assertIn('8x',app.dashboard_resolution_combo.cget('values'))
            self.assertIn('2K',app.dashboard_resolution_combo.cget('values'))
            self.assertIn('4K',app.dashboard_resolution_combo.cget('values'))
            app.output_resolution_var.set('6x')
            self.assertEqual(app.collect()['target_output_resolution'],'6x')
            app._select_profile_mode('Clean Heart')
            self.assertEqual(str(app.dashboard_resolution_combo.cget('state')),'readonly')
            self.assertEqual(fr.TextureComparisonViewer.IMAGE_NAMES,
                             ('Original','Clean Heart','Strong Believer','Fruitful Seed'))
            with tempfile.TemporaryDirectory(dir='tests/.tmp') as directory:
                source=Path(directory)/'star.png';Image.new('RGB',(32,32),(100,80,40)).save(source)
                with patch.object(fr.TextureComparisonViewer,'generate_missing'):
                    viewer=fr.TextureComparisonViewer(app,source,app.collect())
                    self.assertEqual(set(viewer.triple_canvases),set(fr.TextureComparisonViewer.IMAGE_NAMES))
                    viewer._close()
        finally:
            for callback in app.tk.call('after','info'):
                app.after_cancel(callback)
            app.destroy()

    def test_profile_migration_keeps_custom_routes_and_backs_up(self):
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as directory:
            root=Path(directory)
            path=root/'workflow_profiles.json'
            custom=dict(id='my_route',name='My Route',enabled=True,api_path='custom.json')
            path.write_text(json.dumps({'profiles':[custom]}),encoding='utf-8')
            before=path.read_bytes()
            with patch.object(fr,'WORKFLOW_PROFILES_PATH',path),patch.object(fr,'DATA_DIR',root):
                profiles=fr.load_workflow_profiles()
            self.assertEqual(next(x for x in profiles if x['id']=='my_route')['api_path'],'custom.json')
            self.assertTrue(any(x['id']=='fruitful_seed' for x in profiles))
            self.assertEqual((root/'migration_backups/11.10.83/workflow_profiles.json').read_bytes(),before)
