import tempfile
from pathlib import Path
import random
import unittest
from PIL import Image
import texture_fidelity as fidelity


class FidelityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir='tests/.tmp')
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        self.source,self.candidate=root/'source.png',root/'candidate.png'
        rng=random.Random(12)
        image=Image.new('RGBA',(32,12))
        image.putdata([(v,v+30,v//2,255) for v in (rng.randrange(40,120) for _ in range(384))])
        image.save(self.source)

    def test_flat_generated_texture_fails_even_with_correct_size_and_alpha(self):
        Image.new('RGBA',(128,48),(70,110,30,255)).save(self.candidate)
        with self.assertRaisesRegex(ValueError,'Source-detail regression'):
            fidelity.validate(self.source,self.candidate)

    def test_exact_source_recovery_passes_and_preserves_every_texel(self):
        Image.new('RGBA',(128,48),(70,110,30,255)).save(self.candidate)
        self.assertEqual(fidelity.enforce(self.source,self.candidate,allow_source_recovery=True),'source-texel-recovery')
        with Image.open(self.source) as source,Image.open(self.candidate) as actual:
            self.assertEqual(actual.tobytes(),source.resize(actual.size,Image.Resampling.NEAREST).tobytes())

    def test_local_patch_regression_is_rejected_on_thin_recovery(self):
        with Image.open(self.source) as source:
            result=source.resize((128,48),Image.Resampling.NEAREST)
            result.paste((70,110,30,255),(0,0,32,32));result.save(self.candidate)
        self.assertFalse(fidelity.assess(self.source,self.candidate,strict=True)['passed'])

    def test_noise_in_invisible_pixels_cannot_pass_the_detail_floor(self):
        with Image.open(self.source) as image:
            image.paste((0,0,0,0),(0,0,32,4));image.save(self.source)
        result=Image.new('RGBA',(128,48),(70,110,30,255))
        rng=random.Random(8)
        for y in range(16):
            for x in range(128):result.putpixel((x,y),(rng.randrange(256),rng.randrange(256),0,0))
        result.save(self.candidate)
        self.assertFalse(fidelity.assess(self.source,self.candidate)['passed'])

    def test_low_resolution_shape_rule_does_not_capture_previous_soft_icons(self):
        profile={'id':'fruitful_seed'}
        for size in ((32,12),(8,64),(128,4)):
            self.assertTrue(fidelity.thin_recovery(profile,{'size':size,'effect_safe':False}))
        for size in ((16,16),(16,32),(32,32),(8,8)):
            self.assertFalse(fidelity.thin_recovery(profile,{'size':size,'effect_safe':False}))
        self.assertFalse(fidelity.thin_recovery({'id':'midway'},{'size':(32,12),'effect_safe':False}))
