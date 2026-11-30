import os,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import texture_core as core
os.environ['APPDATA']=str(Path('validation/local-only/core-test-runtime').resolve())
import faithful_remaster as fr
import faithful_universal as universal
import test_core_pipeline as pipeline


class CleanCutoutTests(unittest.TestCase):
    def test_continuous_alpha_rgb_recovery_is_general_across_names_and_dimensions(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        for size,name in (((8,8),'small.png'),((16,32),'atlas.png'),((32,32),'surface.png'),((64,32),'unrelated.png')):
            with self.subTest(size=size):
                source=case.dump/name;output=case.load/name
                image=Image.new('RGBA',size)
                image.putdata([((x*7)%200+20,(y*5)%180+30,70,32+round(180*x/(size[0]-1)))
                               for y in range(size[1]) for x in range(size[0])])
                image.save(source)
                surface=core.surface_for_profile(case.profile,core.transparency_info(source))
                self.assertTrue(surface['continuous_alpha']);self.assertFalse(surface['effect_safe'])
                target=(size[0]*4,size[1]*4)
                def native(*args,**kwargs):
                    self.assertEqual(kwargs['workflow_override']['2']['inputs']['model_name'],'RealESRGAN_x4plus.safetensors')
                    dest=case.root/'result.png';Image.new('RGBA',target,(180,120,50,255)).save(dest);return dest
                with patch.object(universal,'run_backend_workflow_to_file',side_effect=native) as backend:
                    self.assertEqual(case.worker().process_one(source),'done')
                self.assertEqual(backend.call_count,1)
                self.assertTrue(core.validate_alpha(source,output))

    def test_nonuniform_continuous_alpha_recovers_rgb_in_worker_and_compare(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        case.soft_image()
        with Image.open(case.source) as im:
            im.putdata([(x*6+20,y*3+70,30,im.getpixel((x,y))[3]) for y in range(32) for x in range(32)])
            im.save(case.source)
        surface=core.surface_for_profile(case.profile,core.transparency_info(case.source))
        self.assertTrue(surface['continuous_alpha']);self.assertFalse(surface['effect_safe'])
        def native(*args,**kwargs):
            self.assertEqual(kwargs['workflow_override']['2']['inputs']['model_name'],'RealESRGAN_x4plus.safetensors')
            dest=case.root/'recovered.png';Image.new('RGBA',(128,128),(180,120,50,255)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=native) as backend:
            self.assertEqual(case.worker().process_one(case.source),'done')
            preview=universal.generate_mode_comparison_output(fr,case.source,case.cfg,'Clean Heart',force=True)
        self.assertEqual(backend.call_count,2)
        for path in (case.output,preview['path']):
            self.assertTrue(core.validate_alpha(case.source,path))

    def fixture(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        source=Image.new('RGBA',(16,16),(150,100,30,0))
        source.paste((150,100,30,96),(3,3,13,13));source.paste((150,100,30,255),(4,4,12,12));source.save(case.source)
        return case

    def test_antialias_does_not_mean_effect_but_continuous_and_explicit_effects_stay_protected(self):
        case=self.fixture();surface=core.transparency_info(case.source)
        self.assertTrue(surface['edge_alpha']);self.assertTrue(surface['effect_safe'])
        updated=core.surface_for_profile(case.profile,surface)
        self.assertFalse(updated['effect_safe']);self.assertTrue(surface['effect_safe'])
        self.assertNotEqual(core.alpha_route(case.profile,surface),core.alpha_route(case.profile,updated))
        self.assertTrue(core.surface_for_profile(case.profile,dict(surface,edge_alpha=False,continuous_alpha=True))['effect_safe'])
        self.assertFalse(core.surface_for_profile(case.profile,dict(surface,edge_alpha=False,continuous_alpha=True,flat_visible_rgb=False))['effect_safe'])
        self.assertTrue(core.surface_for_profile(case.profile,dict(surface,protected_effect=True))['effect_safe'])

    def test_clean_x8_cutout_runs_both_learned_stages_and_keeps_original_alpha(self):
        case=self.fixture();case.cfg['target_output_resolution']='8x'
        def native(*args,**kwargs):
            graph=kwargs['workflow_override']
            self.assertEqual(graph['2']['inputs']['model_name'],'RealESRGAN_x4plus.safetensors')
            dest=case.root/'native.png';Image.new('RGB',(64,64),(180,120,50)).save(dest);return dest
        def sr(*args,**kwargs):
            dest=case.root/'extra.png';Image.new('RGB',(256,256),(180,120,50)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=native) as first, \
             patch.object(fr,'run_comfy_image_workflow_to_file',side_effect=sr) as second:
            self.assertEqual(case.worker().process_one(case.source),'done')
        self.assertEqual(first.call_count,1);self.assertEqual(second.call_count,1)
        self.assertTrue(core.validate_alpha(case.source,case.output))
        with Image.open(case.output) as result:self.assertEqual(result.size,(128,128))

    def test_clean_compare_uses_learned_cutout_rgb_and_native_comparison_size(self):
        case=self.fixture();case.cfg.update(target_output_resolution='8x',size_routing_enabled=True,
                                            size_routing_threshold=64,size_routing_fallback='Fruitful Seed')
        def native(*args,**kwargs):
            self.assertEqual(kwargs['workflow_override']['2']['inputs']['model_name'],'RealESRGAN_x4plus.safetensors')
            dest=case.root/'preview.png';Image.new('RGB',(64,64),(180,120,50)).save(dest);return dest
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=native) as backend:
            result=universal.generate_mode_comparison_output(fr,case.source,case.cfg,'Clean Heart',force=True)
        self.assertEqual(backend.call_count,1)
        self.assertTrue(core.validate_alpha(case.source,result['path']))
        self.assertFalse(case.output.exists())
