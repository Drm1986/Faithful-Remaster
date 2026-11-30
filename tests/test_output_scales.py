import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
os.environ['APPDATA']=str(Path('validation/local-only/core-test-runtime').resolve())
import faithful_remaster as fr
import faithful_universal as universal
import texture_core
import test_core_pipeline as pipeline


class OutputScaleTests(unittest.TestCase):
    def test_fruitful_2k_4k_use_resolution_stage_and_preserve_opacity(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        profile=next(p for p in fr._builtin_workflow_profiles() if p['id']=='fruitful_seed')
        source=Image.new('RGBA',(32,64),(150,100,30,255))
        source.paste((150,100,30,0),(0,0,5,64));source.save(case.source)
        with patch.object(fr,'find_workflow_profile_exact',return_value=profile):
            for policy,expected in (('2K',(1024,2048)),('4K',(2048,4096))):
                with self.subTest(policy=policy):
                    case.cfg.update(faithfulness_preset='Fruitful Seed',target_output_resolution=policy,
                                    min_source_size_for_4k=32,overwrite=True,ignore_existing_silently=False)
                    def base(*args,**kwargs):
                        self.assertIsNone(kwargs['workflow_override'])
                        out=case.root/'native.png';source.resize((128,256)).save(out);return out
                    def sr(url,graph,input_path,*args,**kwargs):
                        out=case.root/'extra.png'
                        with Image.open(input_path) as im:im.resize((512,1024)).save(out)
                        return out
                    with patch.object(universal,'run_backend_workflow_to_file',side_effect=base), \
                         patch.object(fr,'run_comfy_image_workflow_to_file',side_effect=sr) as extra:
                        self.assertEqual(case.worker().process_one(case.source),'done')
                    self.assertEqual(extra.call_count,1)
                    with Image.open(case.output) as im:self.assertEqual(im.size,expected)
                    self.assertTrue(texture_core.validate_processed_alpha(case.source,case.output))

    def test_external_backend_cannot_silently_ignore_requested_scale(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        Image.new('RGB',(32,32),(150,100,30)).save(case.source)
        case.cfg['target_output_resolution']='6x'
        with patch.object(universal,'find_backend_profile',return_value={'id':'external','type':'external_command','enabled':True}), \
             patch.object(universal,'run_backend_workflow_to_file',side_effect=AssertionError('Reject before inference')):
            with self.assertRaisesRegex(ValueError,'6x/8x output requires'):case.worker().process_one(case.source)
        self.assertFalse(case.output.exists())

    def test_scaled_white_stencil_keeps_original_opacity_and_color_contract(self):
        import texture_stencil
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        alpha=case.white_stencil()
        for policy,scale in (('6x',6),('8x',8)):
            case.cfg.update(target_output_resolution=policy,overwrite=True,ignore_existing_silently=False)
            def base(*args,**kwargs):
                out=case.root/'mask.png';alpha.convert('RGB').save(out);return out
            with patch.object(universal,'run_backend_workflow_to_file',side_effect=base), \
                 patch.object(fr,'run_comfy_image_workflow_to_file',side_effect=AssertionError('Do not redraw protected lettering')):
                self.assertEqual(case.worker().process_one(case.source),'done')
            with Image.open(case.output) as im:self.assertEqual(im.size,(32*scale,32*scale))
            self.assertTrue(texture_core.validate_alpha(case.source,case.output))
            self.assertTrue(texture_stencil.validate(case.output,{'encoding':'premultiplied'}))

    def test_exact_source_scale_aspect_and_override_persistence(self):
        Path('tests/.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as directory:
            for policy,scale in (('6x',6),('8x',8)):
                for size in ((32,64),(64,32),(16,16)):
                    self.assertEqual(fr.target_output_dimensions(size,(size[0]*4,size[1]*4),policy),
                                     (size[0]*scale,size[1]*scale))
                self.assertIn(policy,fr.OUTPUT_RESOLUTION_OPTIONS)
            fr.save_texture_resolution_overrides(directory,{'a.png':'6x','b.png':'8x'})
            self.assertEqual(fr.load_texture_resolution_overrides(directory),{'a.png':'6x','b.png':'8x'})
            self.assertEqual(texture_core.normalize_settings({'target_output_resolution':'6x'})['target_output_resolution'],'6x')

    def test_real_worker_all_profiles_scale_and_restore_source_alpha(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        profiles={p['name']:p for p in fr._builtin_workflow_profiles()}
        source=Image.new('RGBA',(32,64),(150,100,30,255));source.paste((150,100,30,0),(0,0,5,64));source.save(case.source)
        with patch.object(fr,'find_workflow_profile_exact',side_effect=lambda n:profiles.get(n)):
            for mode in ('Clean Heart','Strong Believer','Fruitful Seed'):
                for policy,scale in (('6x',6),('8x',8)):
                    with self.subTest(mode=mode,policy=policy):
                        case.cfg.update(faithfulness_preset=mode,target_output_resolution=policy,overwrite=True,ignore_existing_silently=False)
                        def base(*args,**kwargs):
                            out=case.root/'native.png';source.resize((128,256),Image.Resampling.NEAREST).save(out);return out
                        def sr(url,graph,input_path,*args,**kwargs):
                            out=case.root/'extra.png'
                            with Image.open(input_path) as im:im.resize((512,1024),Image.Resampling.NEAREST).save(out)
                            return out
                        with patch.object(universal,'run_backend_workflow_to_file',side_effect=base) as native, \
                             patch.object(fr,'run_comfy_image_workflow_to_file',side_effect=sr) as extra:
                            self.assertEqual(case.worker().process_one(case.source),'done')
                        self.assertEqual(native.call_count,1);self.assertEqual(extra.call_count,1)
                        with Image.open(case.output) as im:self.assertEqual(im.size,(32*scale,64*scale))
                        self.assertTrue(texture_core.validate_alpha(case.source,case.output))
