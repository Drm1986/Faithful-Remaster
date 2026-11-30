import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import texture_routing as routing
import texture_core
os.environ['APPDATA']=str(Path('validation/local-only/core-test-runtime').resolve())
import faithful_remaster as fr
import faithful_universal as universal
import test_core_pipeline as pipeline


class RoutingTests(unittest.TestCase):
    def test_all_main_and_fallback_pairs_with_exact_threshold(self):
        for main in routing.MODES:
            for fallback in routing.MODES:
                cfg=dict(size_routing_enabled=True,size_routing_threshold=64,size_routing_fallback=fallback)
                self.assertEqual(routing.choose(main,cfg,(64,64)),main)
                self.assertEqual(routing.choose(main,cfg,(256,63)),fallback)
                self.assertEqual(routing.choose(main,cfg,(63,256)),fallback)
                self.assertEqual(routing.choose(main,cfg,(128,256)),main)

    def test_disabled_and_invalid_controls(self):
        self.assertEqual(routing.choose('Clean Heart',{},None),'Clean Heart')
        for value in (None,True,0,-1,4097,'a','32.5',float('inf')):
            with self.assertRaises(ValueError):routing.choose('Fruitful Seed',dict(size_routing_enabled=True,size_routing_threshold=value),(32,32))
        with self.assertRaises(ValueError):routing.choose('Fruitful Seed',dict(size_routing_enabled=True,size_routing_fallback='invalid'),(32,32))
        with self.assertRaises(ValueError):routing.choose('Fruitful Seed',dict(size_routing_enabled=True),None)

    def test_shared_resolver_source_size_and_override_priority(self):
        Path('tests/.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as d:
            p=Path(d)/'small.png';Image.new('RGB',(32,128)).save(p)
            profiles={name:dict(name=name,enabled=True) for name in routing.MODES}
            cfg=dict(dump_folder=d,faithfulness_preset='Fruitful Seed',size_routing_enabled=True,
                     size_routing_threshold=64,size_routing_fallback='Strong Believer')
            with patch.object(fr,'find_workflow_profile_exact',side_effect=lambda n:profiles.get(n)):
                self.assertEqual(fr.effective_texture_preset(p,cfg,{}),'Strong Believer')
                self.assertEqual(fr.effective_texture_preset(p,cfg,{'small.png':'Clean Heart'}),'Clean Heart')
                Image.new('RGB',(64,128)).save(p)
                self.assertEqual(fr.effective_texture_preset(p,cfg,{}),'Fruitful Seed')
            self.assertIn('size_routing_threshold',fr.PROFILE_SETTING_KEYS)
            self.assertEqual(texture_core.persistable_settings(cfg)['size_routing_fallback'],'Strong Believer')

    def test_actual_worker_routes_before_tiny_filter_and_preserves_alpha(self):
        # Reuse the real Worker's isolated setup, not a duplicate fake router.
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        profiles={p['name']:p for p in fr._builtin_workflow_profiles()}
        with patch.object(fr,'find_workflow_profile_exact',side_effect=lambda n:profiles.get(n)):
            for main,fallback,size in (('Fruitful Seed','Strong Believer',(16,16)),
                                       ('Fruitful Seed','Clean Heart',(8,8)),
                                       ('Strong Believer','Fruitful Seed',(64,64))):
                with self.subTest(main=main,fallback=fallback,size=size):
                    case.cfg.update(faithfulness_preset=main,size_routing_enabled=True,size_routing_threshold=128,
                                    size_routing_fallback=fallback,overwrite=True,ignore_existing_silently=False)
                    source=Image.new('RGBA',size,(150,100,30,255))
                    if fallback!='Clean Heart':source.putpixel((0,0),(150,100,30,30))
                    source.save(case.source)
                    jobs=[]
                    def backend(fr,server,profile,image,*args,**kwargs):
                        jobs.append(profile['name']);dest=case.root/'generated.png'
                        source.resize((size[0]*4,size[1]*4),Image.Resampling.NEAREST).save(dest)
                        return dest
                    with patch.object(universal,'run_backend_workflow_to_file',side_effect=backend):
                        self.assertEqual(case.worker().process_one(case.source),'done')
                    self.assertEqual(jobs,[fallback])
                    surface=texture_core.surface_for_profile(profiles[fallback],texture_core.transparency_info(case.source))
                    route=texture_core.alpha_route(profiles[fallback],surface)
                    self.assertTrue(texture_core.validate_route_alpha(case.source,case.output,route))

    def test_every_profile_ignores_generated_alpha_policy(self):
        for name in routing.MODES:
            for kind in ('opaque','soft','cutout'):
                self.assertEqual(texture_core.alpha_route(dict(name=name,alpha_policy='workflow'),
                    dict(effect_safe=False,transparent=kind!='opaque',continuous_alpha=kind=='soft'))['mode'],'source')

    def test_compare_modes_bypass_live_size_rule_without_changing_settings(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        profiles={p['name']:p for p in fr._builtin_workflow_profiles()}
        source=Image.new('RGBA',(32,32),(150,100,30,255));source.save(case.source)
        case.cfg.update(faithfulness_preset='Fruitful Seed',size_routing_enabled=True,
                        size_routing_threshold=4096,size_routing_fallback='Clean Heart')
        before=dict(case.cfg);jobs=[]
        def backend(fr,server,profile,image,*args,**kwargs):
            jobs.append(profile['name']);dest=case.root/'compare.png'
            source.resize((128,128),Image.Resampling.NEAREST).save(dest)
            return dest
        with patch.object(fr,'find_workflow_profile_exact',side_effect=lambda n:profiles.get(n)), \
             patch.object(fr,'effective_texture_preset',side_effect=AssertionError('Compare must not use live routing')), \
             patch.object(universal,'run_backend_workflow_to_file',side_effect=backend):
            for mode in routing.MODES:
                result=universal.generate_mode_comparison_output(fr,case.source,case.cfg,mode,force=True)
                self.assertEqual(result['preset'],mode)
                self.assertTrue(texture_core.validate_alpha(case.source,result['path']))
        self.assertEqual(jobs,list(routing.MODES))
        self.assertEqual(case.cfg,before)
        self.assertFalse(case.output.exists())
