import json,tempfile,unittest
from pathlib import Path
from PIL import Image,ImageChops
import fruitful_material as hybrid
import material_comparison as comparison

ROOT=Path('tests/.tmp').resolve();ROOT.mkdir(exist_ok=True)


class FruitfulMaterialTests(unittest.TestCase):
    def test_uniform_donor_color_is_not_transferred(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            p=Path(d);Image.new('RGB',(32,32),(100,90,80)).save(p/'source.png')
            Image.new('RGB',(128,128),(120,100,80)).save(p/'base.png')
            Image.new('RGB',(128,128),(240,240,240)).save(p/'donor.png')
            hybrid.synthesize(p/'base.png',p/'donor.png',p/'source.png',p/'out.png')
            with Image.open(p/'base.png') as a,Image.open(p/'out.png') as b:self.assertIsNone(ImageChops.difference(a,b).getbbox())

    def test_fine_donor_transfer_preserves_masked_out_pixels_and_inputs(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            p=Path(d);Image.new('RGB',(32,32),(120,100,80)).save(p/'source.png')
            Image.new('RGB',(128,128),(120,100,80)).save(p/'base.png')
            donor=Image.new('RGB',(128,128));donor.putdata([((150 if (x//2+y//2)%2 else 90),)*3 for y in range(128) for x in range(128)]);donor.save(p/'donor.png')
            before={name:(p/name).read_bytes() for name in ('source.png','base.png','donor.png')}
            mask=hybrid.synthesize(p/'base.png',p/'donor.png',p/'source.png',p/'out.png')
            with Image.open(p/'base.png') as base,Image.open(p/'out.png') as out:
                delta=ImageChops.difference(base,out)
                self.assertIsNotNone(delta.getbbox())
                zero=mask.point(lambda x:255 if x==0 else 0)
                self.assertIsNone(ImageChops.multiply(delta,Image.merge('RGB',(zero,)*3)).getbbox())
                self.assertLessEqual(max(v[1] for v in delta.getextrema()),12)
            for name,data in before.items():self.assertEqual((p/name).read_bytes(),data)

    def test_rejects_alpha_overwrite_and_wrong_size(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            p=Path(d);Image.new('RGBA',(32,32),(100,100,100,10)).save(p/'source.png')
            Image.new('RGB',(128,128),(100,100,100)).save(p/'base.png')
            with self.assertRaises(ValueError):hybrid.synthesize(p/'base.png',p/'base.png',p/'source.png',p/'base.png')
            with self.assertRaises(ValueError):hybrid.synthesize(p/'base.png',p/'base.png',p/'source.png',p/'out.png')
            Image.new('RGB',(32,32),(100,100,100)).save(p/'source.png')
            Image.new('RGB',(128,64),(100,100,100)).save(p/'donor.png')
            with self.assertRaises(ValueError):hybrid.synthesize(p/'base.png',p/'donor.png',p/'source.png',p/'out.png')

    def test_changed_boundary_is_detected(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            p=Path(d);Image.new('RGB',(32,32),(120,100,80)).save(p/'source.png')
            base=Image.new('RGB',(128,128),(120,100,80));base.save(p/'base.png')
            base.putpixel((0,60),(150,100,80));base.save(p/'candidate.png')
            metrics=hybrid.assess(p/'base.png',p/'candidate.png',p/'source.png')
            self.assertFalse(metrics['boundary_exact'])
            self.assertIn('Replacement boundary changed',metrics['warnings'])

    def test_comparison_and_donor_gate_are_fail_closed(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            p=Path(d);Image.new('RGB',(32,32),(120,100,80)).save(p/'source.png')
            Image.new('RGB',(128,128),(120,100,80)).save(p/'base.png')
            graph=json.loads(Path('workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').read_text());calls=[]
            def run(g,source,prefix,guide):
                calls.append(g);out=p/('temp'+str(len(calls))+'.png')
                with Image.open(source) as im:im.resize((128,128)).save(out)
                return out
            result=comparison.compare_fruitful(p/'source.png',p/'base.png',p/'lab',graph,run,seed=77)
            self.assertEqual(calls[0]['6']['inputs']['seed'],calls[1]['11']['inputs']['seed'])
            self.assertEqual(calls[1]['20']['class_type'],'SeedVR2LoadDiTModel')
            self.assertTrue(any('diagnostic' in r for r in comparison.apply_blockers(result,'restore',p/'source.png',p/'base.png',reviewed=True)))
            self.assertTrue(comparison.apply_blockers(result,'enhance',p/'source.png',p/'base.png',reviewed=True))
            candidate=result['candidates']['enhance']
            candidate['metrics'].update(warnings=[],recommendation='Review visually',fine_detail_gain=.2,
                changed_rgb_mean=1,low_frequency_shift=.1,worst_local_detail_loss=0,original_fidelity_delta=0,
                boundary_exact=True)
            candidate['source_detail']['passed']=True
            self.assertEqual(comparison.apply_blockers(result,'enhance',p/'source.png',p/'base.png',reviewed=True),[])
            candidate['metrics']['boundary_exact']=False
            self.assertTrue(any('boundary' in r for r in comparison.apply_blockers(result,'enhance',p/'source.png',p/'base.png',reviewed=True)))
            candidate['metrics']['boundary_exact']=True;candidate['source_detail']['passed']=False
            self.assertTrue(any('Source-detail' in r for r in comparison.apply_blockers(result,'enhance',p/'source.png',p/'base.png',reviewed=True)))
