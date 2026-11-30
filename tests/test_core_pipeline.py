"""Production worker/preview contracts, not just the extracted alpha helpers."""
from collections import defaultdict
import json
import os
from pathlib import Path
import queue
import tempfile
import threading
import math
import unittest
from unittest.mock import patch
from unittest.mock import MagicMock

from PIL import Image, ImageChops
import texture_core as core
import material_synthesis_lab as lab

# Import the real application with all app data isolated from the installation.
os.environ['APPDATA'] = str(Path('validation/local-only/core-test-runtime').resolve())
import faithful_remaster as fr
import faithful_universal as universal


class CoreTests(unittest.TestCase):
    def setUp(self):
        folder = Path('tests/.tmp').resolve()
        folder.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=folder)
        assert Path(self.tmp.name).resolve().is_relative_to(folder)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dump, self.load = self.root/'dump', self.root/'load'
        self.dump.mkdir(); self.load.mkdir()
        self.source = self.dump/'effect.png'
        self.output = self.load/'effect.png'
        self.graph = json.loads(Path('workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').read_text())
        self.profile = {'name': 'Clean Heart', 'id': 'midway', 'enabled': True,
                        'api_path': str(Path('workflows/Faithful_RGB_Workflow_API_Clean_Heart.json').resolve()),
                        'load_node': '1', 'save_node': '4', 'output_scale': 4}
        self.backend = {'id': 'test', 'name': 'Test', 'type': 'comfyui', 'api_url': 'http://127.0.0.1:8188'}
        self.cfg = dict(fr.DEFAULT_CONFIG, dump_folder=str(self.dump), load_folder=str(self.load),
                        profile_dir=str(self.root/'profile'), emulator='Generic', enable_hash_cache=False,
                        target_output_resolution='Keep current (4x)', faithfulness_preset='Clean Heart',
                        skip_tiny_textures_before_comfy=True, enable_separate_alpha_workflow=True,
                        preserve_alpha=False, alpha_workflow_invert_output=True, detail_recovery_style='Material Rich')
        for obj, name, value in ((fr, 'find_workflow_profile_exact', self.profile),
                                 (universal, 'find_backend_profile', self.backend),
                                 (fr, 'validate_comfy_api_workflow', {'workflow': self.graph, 'path': Path(self.profile['api_path']), 'load_node': '1', 'save_node': '4'})):
            p = patch.object(obj, name, return_value=value); p.start(); self.addCleanup(p.stop)
        p = patch.object(universal, 'check_processing_backend', return_value={'online': True})
        p.start(); self.addCleanup(p.stop)

    def soft_image(self, size=(32, 32)):
        im = Image.new('RGBA', size)
        im.putdata([(255, 140, 30, round(200*(1-x/(size[0]-1)))) for y in range(size[1]) for x in range(size[0])])
        im.save(self.source)
        return im

    def worker(self):
        w = fr.Worker(self.cfg, queue.Queue(), threading.Event(), threading.Event(), threading.Event(), defaultdict(int))
        w.wait_for_comfy_online = lambda *_: None
        w.wait_for_vram_budget = lambda: None
        return w

    def fruitful(self):
        self.profile.update(id='fruitful_seed', name='Fruitful Seed',
                            alpha_policy='source', native_size_only=True,
                            api_path=str(Path('workflows/Faithful_RGB_Workflow_API_Fruitful_Seed.json').resolve()))
        self.cfg['faithfulness_preset']='Fruitful Seed'
        image=Image.new('RGBA',(32,32),(190,140,20,0))
        image.paste((190,140,20,255),(8,8,24,24)); image.save(self.source)
        result=Image.new('RGB',(128,128),(200,150,30))
        result.putalpha(image.getchannel('A').resize((128,128),Image.Resampling.BILINEAR))
        return result

    def test_fruitful_retains_rgb_and_restores_original_alpha_without_extra_passes(self):
        expected=self.fruitful()
        self.cfg['target_output_resolution']='4K'
        def run(*args,**kwargs):
            self.assertEqual(kwargs['workflow_override']['4']['inputs']['images'],['11',0])
            dest=self.root/'generated.png';expected.save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run), patch.object(
                fr,'perform_optional_detail_super_resolution',side_effect=AssertionError('No extra SR')):
            self.assertEqual(self.worker().process_one(self.source),'done')
        with Image.open(self.output) as actual:
            self.assertEqual(actual.convert('RGB').tobytes(),expected.convert('RGB').tobytes())
            self.assertEqual(actual.getchannel('A').tobytes(),core.original_alpha(self.source,actual.size).tobytes())

    def test_fruitful_separate_alpha_survives_save_and_comparison(self):
        expected=self.fruitful()
        self.profile['alpha_policy']='workflow'
        mask=core.original_alpha(self.source,expected.size)
        mask.putpixel((60,60),220)
        expected.putalpha(mask)
        self.assertNotEqual(mask.tobytes(),core.original_alpha(self.source,expected.size).tobytes())
        def run(*args,**kwargs):
            self.assertIsNone(kwargs['workflow_override'])
            dest=self.root/'separate-alpha.png';expected.save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
            preview=universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Fruitful Seed',force=True)
        for path in (self.output,preview['path']):
            with Image.open(path) as image:self.assertEqual(image.getchannel('A').tobytes(),mask.tobytes())

    def test_fruitful_separate_alpha_rejects_flat_mask_and_keeps_output(self):
        expected=self.fruitful();expected.save(self.output)
        self.profile['alpha_policy']='workflow'
        self.cfg.update(overwrite=True,ignore_existing_silently=False)
        before=self.output.read_bytes()
        def run(*args,**kwargs):
            dest=self.root/'flat-alpha.png';Image.new('RGBA',expected.size,(190,140,20,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            with self.assertRaisesRegex(ValueError,'flat'):self.worker().process_one(self.source)
        self.assertEqual(before,self.output.read_bytes())

    def test_clean_and_strong_attach_existing_alpha_in_worker_and_compare(self):
        expected=self.fruitful()
        mask=core.original_alpha(self.source,expected.size);mask.putpixel((60,60),220);expected.putalpha(mask)
        for pid,name in (('midway','Clean Heart'),('strong_believer','Strong Believer')):
            with self.subTest(mode=name):
                self.profile.update(id=pid,name=name,alpha_policy='workflow',native_size_only=False,
                    api_path=str(Path('workflows/Faithful_RGB_Workflow_API_'+name.replace(' ','_')+'.json').resolve()))
                self.cfg.update(faithfulness_preset=name,overwrite=True,ignore_existing_silently=False)
                def run(*args,**kwargs):
                    graph=kwargs['workflow_override']
                    self.assertEqual(graph['4']['inputs']['images'],['separate_alpha_join',0])
                    self.assertEqual(graph['separate_alpha_10']['inputs']['model_name'],'4x-UltraSharpV2.safetensors')
                    self.assertEqual(graph['separate_alpha_6']['inputs']['mask'],['1',1])
                    self.assertNotIn('KSampler',[n['class_type'] for n in graph.values()])
                    dest=self.root/'separate.png';expected.save(dest);return dest
                with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
                    self.assertEqual(self.worker().process_one(self.source),'done')
                    preview=universal.generate_mode_comparison_output(fr,self.source,self.cfg,name,force=True)
                for path in (self.output,preview['path']):
                    with Image.open(path) as image:self.assertEqual(image.getchannel('A').tobytes(),mask.tobytes())

    def test_fruitful_cached_original_mask_survives_restore(self):
        expected=self.fruitful()
        expected.putalpha(core.original_alpha(self.source,expected.size))
        cached=self.root/'cached.png';expected.save(cached)
        self.cfg['enable_hash_cache']=True
        worker=self.worker();worker.cache_file_for_hash=lambda *_:cached
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('Cache must be used')):
            self.assertEqual(worker.process_one(self.source),'cache_hit_restored')
        with Image.open(self.output) as actual:self.assertEqual(actual.tobytes(),expected.tobytes())

    def test_fruitful_flat_generated_mask_is_replaced_with_original_opacity(self):
        self.fruitful().save(self.output)
        before=self.output.read_bytes()
        self.cfg.update(overwrite=True,ignore_existing_silently=False)
        def run(*_,**kwargs):
            dest=self.root/'bad.png';Image.new('RGBA',(128,128),(200,150,30,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_cached_learned_alpha_cannot_bypass_original_opacity_contract(self):
        expected=self.fruitful();cached=self.root/'old-mask.png';expected.save(cached)
        self.cfg['enable_hash_cache']=True
        worker=self.worker();worker.cache_file_for_hash=lambda *_:cached
        def run(*args,**kwargs):
            dest=self.root/'new-rgb.png';expected.save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run) as backend:
            self.assertEqual(worker.process_one(self.source),'done_cached')
            self.assertEqual(backend.call_count,1)
        self.assertTrue(core.validate_alpha(self.source,self.output))
        self.assertTrue(core.validate_alpha(self.source,cached))

    def test_fruitful_preview_uses_same_original_alpha_contract(self):
        expected=self.fruitful()
        def run(*_,**kwargs):
            self.assertEqual(kwargs['workflow_override']['4']['inputs']['images'],['11',0])
            dest=self.root/'generated.png';expected.save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            result=universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Fruitful Seed',force=True)
        with Image.open(result['path']) as actual:self.assertEqual(actual.convert('RGB').tobytes(),expected.convert('RGB').tobytes())
        self.assertTrue(core.validate_alpha(self.source,result['path']))
        self.assertFalse(self.output.exists())
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('Cached preview')):
            self.assertTrue(universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Fruitful Seed')['cache_hit'])

    def test_fruitful_effect_stays_protected(self):
        self.fruitful();self.soft_image()
        worker=self.worker()
        worker.texture_material_overrides={fr.texture_override_key(self.source,self.dump):{'style':'Faithful','material':'Effect / Glow'}}
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('No AI for effects')):
            self.assertEqual(worker.process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_fruitful_soft_alpha_runs_native_seed_rgb_and_preserves_opacity(self):
        self.fruitful();self.soft_image()
        jobs=[]
        def run(*_,**kwargs):
            graph=kwargs['workflow_override'];jobs.append(graph)
            self.assertEqual(graph['4']['inputs']['images'],['11',0])
            self.assertEqual(graph['11']['class_type'],'SeedVR2VideoUpscaler')
            self.assertNotIn('110',graph)
            dest=self.root/'native.png';Image.new('RGBA',(128,128),(100,170,30,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertEqual(len(jobs),1)
        self.assertTrue(core.validate_alpha(self.source,self.output))
        with Image.open(self.output) as actual:self.assertEqual(actual.getpixel((0,0))[:3],(100,170,30))

    def test_fruitful_antialiased_edges_preserve_original_alpha(self):
        expected=self.fruitful()
        with Image.open(self.source) as image:
            smoothed=image.copy()
            smoothed.paste((190,140,20,90),(7,7,25,25))
            smoothed.paste((190,140,20,255),(8,8,24,24))
            smoothed.save(self.source)
        surface=core.transparency_info(self.source)
        self.assertTrue(surface['edge_alpha'])
        route=core.alpha_route(self.profile,core.surface_for_profile(self.profile,surface))
        self.assertEqual(route['mode'],'source')
        def run(*_,**kwargs):
            self.assertEqual(kwargs['workflow_override']['4']['inputs']['images'],['11',0])
            dest=self.root/'native.png';expected.save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        with Image.open(self.output) as actual:self.assertEqual(actual.convert('RGB').tobytes(),expected.convert('RGB').tobytes())
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_fruitful_continuous_alpha_preview_still_uses_seed(self):
        self.fruitful();self.soft_image()
        def run(*_,**kwargs):
            self.assertEqual(kwargs['workflow_override']['4']['inputs']['images'],['11',0])
            dest=self.root/'preview.png';Image.new('RGBA',(128,128),(100,170,30,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            result=universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Fruitful Seed',force=True)
        self.assertTrue(core.validate_alpha(self.source,result['path']))

    def test_fruitful_soft_cache_requires_continuous_alpha_contract(self):
        self.fruitful();self.soft_image()
        cached=self.root/'soft-cache.png';Image.new('RGBA',(128,128),(20,170,80,255)).save(cached)
        core.restore_alpha(self.source,cached)
        self.cfg['enable_hash_cache']=True
        worker=self.worker();worker.cache_file_for_hash=lambda *_:cached
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('Cached opacity')):
            self.assertEqual(worker.process_one(self.source),'cache_hit_restored')
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_fruitful_protected_radial_glow_remains_source_recovery(self):
        self.fruitful()
        image=Image.new('RGBA',(32,32))
        image.putdata([(v,v,v,255) for v in [round(120*math.exp(-((x-15.5)**2+(y-15.5)**2)/45))
                       for y in range(32) for x in range(32)]])
        image.save(self.source)
        self.assertTrue(core.transparency_info(self.source)['protected_effect'])
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('Protect radial lights')):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_soft_alpha_policy_is_profile_specific_and_cache_versioned(self):
        self.fruitful();self.soft_image()
        surface=core.transparency_info(self.source)
        old=core.surface_for_profile({'id':'midway'},surface)
        new=core.surface_for_profile(self.profile,surface)
        self.assertTrue(old['effect_safe'])
        self.assertFalse(new['effect_safe'])
        self.assertEqual(core.alpha_route(self.profile,new)['policy'],core.VERSION)
        self.assertNotEqual(core.VERSION,'source-or-separate-alpha-and-luminance-effects-v4')

    def detail_image(self,size=(32,12)):
        import random
        rng=random.Random(7)
        image=Image.new('RGBA',size)
        image.putdata([(v,v+30,20,255) for v in (rng.randrange(40,120) for _ in range(size[0]*size[1]))])
        image.paste((0,0,0,0),(0,0,size[0],2))
        image.save(self.source)
        return image

    def test_thin_texture_uses_non_diffusion_sr_with_exact_alpha_and_detail_fallback(self):
        self.fruitful();original=self.detail_image()
        def run(*_,**kwargs):
            graph=kwargs['workflow_override']
            self.assertNotIn('KSampler',[node['class_type'] for node in graph.values()])
            self.assertEqual(graph['2']['inputs']['model_name'],'RealESRGAN_x4plus.safetensors')
            dest=self.root/'generated.png';Image.new('RGBA',(128,48),(70,100,20,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        with Image.open(self.output) as result:
            self.assertEqual(result.tobytes(),original.resize((128,48),Image.Resampling.NEAREST).tobytes())

    def test_thin_preview_uses_same_recovery_as_production(self):
        self.fruitful();original=self.detail_image()
        def run(*_,**kwargs):
            self.assertNotIn('KSampler',[node['class_type'] for node in kwargs['workflow_override'].values()])
            dest=self.root/'generated.png';Image.new('RGBA',(128,48),(70,100,20,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            result=universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Fruitful Seed',force=True)
        with Image.open(result['path']) as image:
            self.assertEqual(image.tobytes(),original.resize((128,48),Image.Resampling.NEAREST).tobytes())

    def test_opaque_thin_texture_is_not_dropped_by_tiny_filter(self):
        self.fruitful();original=self.detail_image().convert('RGB');original.save(self.source)
        def run(*_,**kwargs):
            self.assertNotIn('KSampler',[node['class_type'] for node in kwargs['workflow_override'].values()])
            dest=self.root/'generated.png';original.resize((128,48),Image.Resampling.NEAREST).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        with Image.open(self.output) as result:
            self.assertEqual(result.convert('RGB').tobytes(),original.resize((128,48),Image.Resampling.NEAREST).tobytes())

    def test_detail_regression_on_regular_seed_keeps_existing_output(self):
        self.fruitful();self.detail_image((32,32))
        Image.new('RGBA',(128,128),(75,100,25,255)).save(self.output)
        before=self.output.read_bytes()
        self.cfg.update(overwrite=True,ignore_existing_silently=False)
        def run(*_,**kwargs):
            self.assertEqual(kwargs['workflow_override']['4']['inputs']['images'],['11',0])
            dest=self.root/'generated.png';Image.new('RGBA',(128,128),(70,100,20,255)).save(dest)
            core.restore_alpha(self.source,dest)
            return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            with self.assertRaisesRegex(ValueError,'Source-detail regression'):self.worker().process_one(self.source)
        self.assertEqual(before,self.output.read_bytes())

    def test_smoothed_cache_cannot_bypass_detail_floor(self):
        self.fruitful();self.detail_image()
        cached=self.root/'bad-cache.png';Image.new('RGBA',(128,48),(70,100,20,255)).save(cached)
        core.restore_alpha(self.source,cached)
        self.cfg.update(enable_hash_cache=True,overwrite=True,ignore_existing_silently=False)
        Image.new('RGBA',(128,48),(75,100,25,255)).save(self.output)
        before=self.output.read_bytes()
        worker=self.worker();worker.cache_file_for_hash=lambda *_:cached
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=RuntimeError('Offline')):
            with self.assertRaisesRegex(RuntimeError,'Offline'):worker.process_one(self.source)
        self.assertEqual(before,self.output.read_bytes())

    def white_stencil(self):
        self.fruitful()
        alpha=Image.new('L',(32,32),0)
        alpha.paste(255,(4,8,20,24))
        for y in range(10,18):alpha.putpixel((3,y),100)
        Image.merge('RGBA',(alpha,alpha,alpha,alpha)).save(self.source)
        return alpha.resize((128,128),Image.Resampling.BILINEAR)

    def strong(self):
        self.profile.update(id='strong_believer',name='Strong Believer',alpha_policy='source',native_size_only=False,
            api_path=str(Path('workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').resolve()))
        self.cfg['faithfulness_preset']='Strong Believer'

    def test_strong_soft_opacity_runs_native_sr_instead_of_blurry_source_only(self):
        self.strong();self.soft_image()
        def run(*_,**kwargs):
            graph=kwargs['workflow_override']
            self.assertNotIn('KSampler',[n['class_type'] for n in graph.values()])
            self.assertEqual(graph['2']['inputs']['model_name'],'4x-UltraSharpV2.safetensors')
            dest=self.root/'generated.png';Image.new('RGBA',(128,128),(255,150,30,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))
        with Image.open(self.output) as actual:self.assertEqual(actual.getpixel((10,10))[:3],(255,150,30))

    def test_strong_small_opaque_uses_native_sr_without_vae(self):
        self.strong();source=self.detail_image((16,16)).convert('RGB');source.save(self.source)
        def run(*_,**kwargs):
            graph=kwargs['workflow_override']
            self.assertNotIn('VAEEncode',[n['class_type'] for n in graph.values()])
            dest=self.root/'generated.png';source.resize((64,64),Image.Resampling.NEAREST).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')

    def test_strong_tiny_opaque_is_not_dropped_before_route_selection(self):
        self.strong();source=self.detail_image((8,8)).convert('RGB');source.save(self.source)
        def run(*_,**kwargs):
            dest=self.root/'generated.png';source.resize((32,32),Image.Resampling.NEAREST).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')

    def test_strong_large_detail_regression_cannot_replace_previous_output(self):
        self.strong();self.detail_image((64,64)).convert('RGB').save(self.source)
        self.cfg.update(overwrite=True,ignore_existing_silently=False)
        Image.new('RGBA',(256,256),(90,120,40,255)).save(self.output);before=self.output.read_bytes()
        def run(*_,**kwargs):
            self.assertIsNone(kwargs.get('workflow_override'))
            dest=self.root/'generated.png';Image.new('RGBA',(256,256),(90,120,40,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            with self.assertRaisesRegex(ValueError,'Source-detail regression'):self.worker().process_one(self.source)
        self.assertEqual(self.output.read_bytes(),before)

    def test_strong_white_logo_rejects_learned_opacity_change(self):
        alpha=self.white_stencil();self.strong()
        alpha.putpixel((12,48),110)
        def run(*_,**kwargs):
            graph=kwargs['workflow_override']
            self.assertEqual(graph['4']['inputs']['images'],['112',0])
            self.assertNotIn('KSampler',[n['class_type'] for n in graph.values()])
            dest=self.root/'mask.png';alpha.convert('RGB').save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        with Image.open(self.output) as actual:
            original=core.original_alpha(self.source,actual.size)
            self.assertEqual(actual.getchannel('A').tobytes(),original.tobytes())
            self.assertEqual(actual.getchannel('R').tobytes(),original.tobytes())

    def test_strong_tagged_glow_keeps_protected_source_path(self):
        self.strong();self.soft_image();worker=self.worker()
        worker.texture_material_overrides={fr.texture_override_key(self.source,self.dump):{'style':'Faithful','material':'Effect / Glow'}}
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('Explicit effects remain protected')):
            self.assertEqual(worker.process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_strong_comparison_matches_small_sr_routing(self):
        self.strong();source=self.detail_image((16,16))
        def run(*_,**kwargs):
            self.assertNotIn('KSampler',[n['class_type'] for n in kwargs['workflow_override'].values()])
            dest=self.root/'generated.png';source.resize((64,64),Image.Resampling.NEAREST).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            result=universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Strong Believer',force=True)
        self.assertTrue(core.validate_alpha(self.source,result['path']))

    def test_strong_thin_recovery_keeps_the_strong_ultrasharp_model(self):
        self.strong();source=self.detail_image()
        def run(*_,**kwargs):
            self.assertEqual(kwargs['workflow_override']['2']['inputs']['model_name'],'4x-UltraSharpV2.safetensors')
            dest=self.root/'generated.png';source.resize((128,48),Image.Resampling.NEAREST).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_strong_external_backend_does_not_receive_native_stencil_assumptions(self):
        self.white_stencil();self.strong();self.backend['type']='external_command'
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('Legacy protected route for external backend')):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_white_stencil_worker_keeps_rgb_and_alpha_in_agreement(self):
        alpha=self.white_stencil()
        def run(*_,**kwargs):
            graph=kwargs['workflow_override']
            self.assertNotIn('KSampler',[n['class_type'] for n in graph.values()])
            self.assertEqual(graph['4']['inputs']['images'],['112',0])
            dest=self.root/'mask.png';alpha.convert('RGB').save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        with Image.open(self.output) as actual:
            self.assertEqual(actual.tobytes(),Image.merge('RGBA',(alpha,alpha,alpha,alpha)).tobytes())

    def test_processed_stencil_survives_worker_and_compare_without_source_reset(self):
        for pid,name in (('strong_believer','Strong Believer'),('fruitful_seed','Fruitful Seed')):
            with self.subTest(mode=name):
                mask=self.white_stencil();mask.putpixel((45,45),220)
                self.profile.update(id=pid,name=name,alpha_policy='workflow')
                self.cfg.update(faithfulness_preset=name,target_output_resolution='Workflow native (4x)',
                                overwrite=True,ignore_existing_silently=False)
                self.assertNotEqual(mask.tobytes(),core.original_alpha(self.source,mask.size).tobytes())
                def run(*args,**kwargs):
                    graph=kwargs['workflow_override']
                    self.assertEqual(graph['4']['inputs']['images'],['112',0])
                    self.assertNotIn('KSampler',[n['class_type'] for n in graph.values()])
                    dest=self.root/'processed-mask.png';mask.convert('RGB').save(dest);return dest
                with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
                    self.assertEqual(self.worker().process_one(self.source),'done')
                    preview=universal.generate_mode_comparison_output(fr,self.source,self.cfg,name,force=True)
                for path in (self.output,preview['path']):
                    with Image.open(path) as actual:
                        self.assertEqual(actual.getchannel('A').tobytes(),mask.tobytes())
                        self.assertEqual(actual.getchannel('R').tobytes(),mask.tobytes())

    def test_white_stencil_preview_uses_same_mask_only_route(self):
        alpha=self.white_stencil()
        def run(*_,**kwargs):
            self.assertEqual(kwargs['workflow_override']['4']['inputs']['images'],['112',0])
            dest=self.root/'mask.png';alpha.convert('RGB').save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            result=universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Fruitful Seed',force=True)
        with Image.open(result['path']) as actual:
            self.assertEqual(actual.getchannel('R').tobytes(),alpha.tobytes())
            self.assertEqual(actual.getchannel('A').tobytes(),alpha.tobytes())

    def test_white_stencil_cache_rejects_generated_dark_holes(self):
        alpha=self.white_stencil()
        cached=self.root/'bad-cache.png'
        image=Image.merge('RGBA',(alpha,alpha,alpha,alpha));image.putpixel((40,40),(0,0,0,255));image.save(cached)
        self.cfg.update(enable_hash_cache=True,overwrite=True,ignore_existing_silently=False)
        Image.new('RGBA',(128,128),(255,255,255,255)).save(self.output)
        before=self.output.read_bytes()
        worker=self.worker();worker.cache_file_for_hash=lambda *_:cached
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=RuntimeError('Offline')):
            with self.assertRaisesRegex(RuntimeError,'Offline'):worker.process_one(self.source)
        self.assertEqual(self.output.read_bytes(),before)

    def test_fruitful_rejects_missing_and_inverted_alpha(self):
        expected=self.fruitful()
        expected.convert('RGB').save(self.output)
        with self.assertRaisesRegex(ValueError,'missing'):core.validate_processed_alpha(self.source,self.output)
        expected.putalpha(ImageChops.invert(expected.getchannel('A')));expected.save(self.output)
        with self.assertRaisesRegex(ValueError,'shape'):core.validate_processed_alpha(self.source,self.output)

    def test_soft_glow_never_submits_ai_or_generated_alpha(self):
        self.soft_image()
        before = self.source.read_bytes()
        with patch.object(universal, 'run_backend_workflow_to_file', side_effect=AssertionError('Glow must not use AI')):
            self.assertEqual(self.worker().process_one(self.source), 'done')
        self.assertTrue(core.validate_alpha(self.source, self.output))
        self.assertEqual(before, self.source.read_bytes())
        with Image.open(self.output) as image:
            self.assertEqual(image.size, (128, 128))
            self.assertGreater(len(set(image.getchannel('A').tobytes())), 32)
            self.assertEqual(image.getpixel((20,20))[:3], (255,140,30))

    def test_tiny_glow_is_not_dropped(self):
        self.soft_image((8, 8))
        with patch.object(universal, 'run_backend_workflow_to_file', side_effect=AssertionError('No AI')):
            self.assertEqual(self.worker().process_one(self.source), 'done')
        self.assertTrue(self.output.is_file())

    def test_cutout_has_no_sampler_and_exact_binary_alpha(self):
        im = Image.new('RGBA', (32,32), (70, 180, 40, 0))
        im.paste((70,180,40,255), (8,8,24,24)); im.save(self.source)
        submitted=[]
        def run(*args, **kwargs):
            submitted.append(kwargs['workflow_override'])
            dest=self.root/'backend.png'
            Image.new('RGBA',(128,128),(80,190,50,10)).save(dest)
            return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertTrue(submitted)
        self.assertNotIn('KSampler',[n['class_type'] for n in submitted[0].values()])
        self.assertTrue(core.validate_alpha(self.source,self.output))
        with Image.open(self.output) as image:
            self.assertEqual(set(image.getchannel('A').tobytes()),{0,255})

    def test_opaque_recovery_keeps_original_workflow_and_forces_opaque_output(self):
        Image.new('RGB',(32,32),(100,100,100)).save(self.source)
        def run(*args, **kwargs):
            self.assertIsNone(kwargs.get('workflow_override'))
            dest=self.root/'backend.png'
            Image.new('RGBA',(128,128),(120,120,120,30)).save(dest)
            return dest
        w=self.worker()
        w.texture_material_overrides={fr.texture_override_key(self.source,self.dump):{'style':'Aggressive Reconstruction','material':'Stone'}}
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            self.assertEqual(w.process_one(self.source),'done')
        with Image.open(self.output) as image:
            self.assertEqual(image.getchannel('A').getextrema(),(255,255))

    def test_comparison_obeys_same_glow_contract(self):
        self.soft_image()
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('No AI for soft effects')):
            result=universal.generate_mode_comparison_output(fr,self.source,self.cfg,'Clean Heart',force=True)
        self.assertTrue(core.validate_alpha(self.source,result['path']))

    def test_final_alpha_comes_from_source_once_after_sr(self):
        self.soft_image()
        self.output.write_bytes(self.source.read_bytes())
        core.restore_alpha(self.source,self.output)
        with Image.open(self.output) as image:
            rgb=image.convert('RGB').resize((256,256)); rgb.save(self.output)
        fr.reattach_alpha(self.source,self.output,'nearest','generated',10)
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_flat_or_inverted_generated_alpha_cannot_replace_source(self):
        self.soft_image()
        Image.new('RGB',(128,128),(255,120,50)).save(self.output)
        mask=self.root/'mask.png'; Image.new('L',(128,128),255).save(mask)
        fr.apply_alpha_image_to_rgba(self.output,mask,True,self.source)
        self.assertTrue(core.validate_alpha(self.source,self.output))

    def test_dual_guide_material_graph_model_specific_sampling(self):
        for checkpoint, cfg in [('dreamshaperXL_lightningDPMSDE.safetensors',2),('sd_xl_base_1.0.safetensors',4.5)]:
            self.graph['11']['inputs']['ckpt_name']=checkpoint
            graph=lab.build_refinement_graph(self.graph,'Balanced','Stone')
            self.assertEqual(graph['7']['inputs']['image'],['13',0])
            self.assertEqual(graph['5']['inputs']['pixels'],['1',0])
            self.assertEqual(graph['6']['inputs']['cfg'],cfg)
            self.assertEqual(graph['12']['class_type'],'VAEDecodeTiled')

    def test_opacity_contract_rejects_changed_mask(self):
        self.soft_image()
        Image.new('RGBA',(128,128),(255,120,50,255)).save(self.output)
        with self.assertRaises(ValueError): core.validate_alpha(self.source,self.output)

    def test_invalid_cache_and_failed_inference_keep_previous_output(self):
        Image.new('RGB',(32,32),(100,100,100)).save(self.source)
        Image.new('RGB',(128,128),(75,75,75)).save(self.output)
        before=self.output.read_bytes()
        invalid=self.root/'invalid-cache.png'
        invalid.write_bytes(b'not an image')
        self.cfg.update(enable_hash_cache=True,overwrite=True,ignore_existing_silently=False)
        w=self.worker(); w.cache_file_for_hash=lambda *_: invalid
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=RuntimeError('Backend offline')):
            with self.assertRaises(RuntimeError): w.process_one(self.source)
        self.assertEqual(before,self.output.read_bytes())

    def test_dump_change_during_inference_aborts_commit(self):
        Image.new('RGB',(32,32),(100,100,100)).save(self.source)
        Image.new('RGB',(128,128),(75,75,75)).save(self.output)
        before=self.output.read_bytes()
        self.cfg.update(overwrite=True,ignore_existing_silently=False)
        def run(*_,**kwargs):
            Image.new('RGB',(32,32),(30,30,30)).save(self.source)
            temp=self.root/'backend.png'; Image.new('RGB',(128,128),(140,140,140)).save(temp)
            return temp
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=run):
            with self.assertRaisesRegex(ValueError,'Dump changed'): self.worker().process_one(self.source)
        self.assertEqual(before,self.output.read_bytes())

    def test_opaque_radial_glow_bypasses_diffusion_without_inventing_alpha(self):
        im=Image.new('RGBA',(64,64))
        im.putdata([(v,v,v,255) for v in [round(120*math.exp(-((x-31.5)**2+(y-31.5)**2)/180))
                    for y in range(64) for x in range(64)]])
        im.save(self.source)
        self.assertTrue(core.transparency_info(self.source)['luminance_glow'])
        with self.assertRaisesRegex(ValueError,'Glow/light maps'):
            lab.validate_opaque_surface(self.source,'Stone')
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('No AI on luminance glow')):
            self.assertEqual(self.worker().process_one(self.source),'done')
        self.assertTrue(core.validate_alpha(self.source,self.output))
        with Image.open(self.output) as result:
            self.assertEqual(result.getchannel('A').getextrema(),(255,255))

    def test_grayscale_material_and_hard_disk_are_not_mistaken_for_glow(self):
        from PIL import ImageDraw
        import random
        rng=random.Random(4)
        image=Image.new('L',(64,64)); image.putdata([rng.randint(20,200) for _ in range(4096)])
        self.assertFalse(core.is_luminance_glow(image))
        image=Image.new('L',(64,64),0); ImageDraw.Draw(image).ellipse((15,15,49,49),fill=120)
        self.assertFalse(core.is_luminance_glow(image))

    def test_explicit_effect_tag_handles_unknown_colored_effects(self):
        Image.new('RGBA',(32,32),(190,40,10,255)).save(self.source)
        self.assertFalse(core.transparency_info(self.source)['effect_safe'])
        self.assertTrue(core.transparency_info(self.source,'Effect / Glow')['effect_safe'])

    def test_each_uploaded_input_uses_a_distinct_server_filename(self):
        import re
        Image.new('RGB',(32,32),(20,20,20)).save(self.source)
        names=[]
        def uploaded(request,**kwargs):
            name=re.search(br'filename="([^"]+)"',request.data).group(1).decode()
            names.append(name)
            response=MagicMock(); response.__enter__.return_value=response
            response.read.return_value=json.dumps({'name':name,'subfolder':'test'}).encode()
            return response
        with patch.object(fr.urllib.request,'urlopen',side_effect=uploaded):
            first=fr.upload_to_comfy('http://test',self.source)
            second=fr.upload_to_comfy('http://test',self.source)
        self.assertNotEqual(first,second)
        self.assertEqual(len(set(names)),2)

    def test_retired_knobs_are_not_saved_or_resurrected(self):
        cleaned=core.persistable_settings(self.cfg)
        self.assertFalse(core.RETIRED_SETTINGS.intersection(cleaned))
        runtime=core.normalize_settings(cleaned)
        self.assertTrue(runtime['preserve_alpha'])
        self.assertFalse(runtime['enable_separate_alpha_workflow'])

    def test_auto_does_not_add_another_resize_or_sr_pass(self):
        self.assertEqual(fr.target_output_dimensions((256,256),(1024,1024),'Auto'),(1024,1024))
        self.assertEqual(fr.target_output_dimensions((256,256),(1024,1024),'4K',force_4k=True),(4096,4096))
        fr.save_texture_resolution_overrides(self.root,{'test':'Auto'})
        self.assertEqual(fr.load_texture_resolution_overrides(self.root),{'test':'Workflow native (4x)'})

    def test_settings_backup_precedes_cleanup_and_is_not_overwritten(self):
        config=self.root/'config.json'; previous=b'{"preserve_alpha":false}'
        config.write_bytes(previous)
        with patch.object(fr,'CONFIG_PATH',config),patch.object(fr,'DATA_DIR',self.root),patch.object(fr,'APP_VERSION','test-build'):
            fr.save_config(self.cfg)
            backup=self.root/'migration_backups/test-build/config.json'
            self.assertEqual(backup.read_bytes(),previous)
            fr.save_config(dict(self.cfg,overwrite=True))
            self.assertEqual(backup.read_bytes(),previous)
            self.assertTrue(json.loads(config.read_text())['preserve_alpha'])


if __name__=='__main__': unittest.main()
