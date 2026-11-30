import copy
import json
from pathlib import Path
import random
import shutil
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageFilter
import material_comparison as comparison
import material_synthesis_v2 as v2


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        test_temp = Path('tests/.tmp').resolve()
        test_temp.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=test_temp)
        assert Path(self.tmp.name).resolve().is_relative_to(test_temp)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source, self.base, self.ref = [self.root / (n + '.png') for n in ('dump', 'baseline', 'reference')]
        Image.new('RGB', (32, 32), (110, 105, 100)).save(self.source)
        rng = random.Random(20)
        image = Image.new('RGB', (128, 128))
        image.putdata([(v, v, v) for v in [110 + rng.randint(-6, 6) for _ in range(128*128)]])
        image.save(self.base)
        image.save(self.ref)
        self.graph = json.loads(Path('workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').read_text())
        self.calls = []

    def backend(self, graph, staging, prefix, *_):
        self.calls.append((copy.deepcopy(graph), Path(staging).read_bytes(), prefix))
        dest = self.root / ('backend' + str(len(self.calls)) + '.png')
        shutil.copyfile(staging, dest)
        return dest

    def run_compare(self, **kwargs):
        return comparison.compare(self.source, self.base, self.ref, self.root/'lab',
                                  self.graph, self.backend, **kwargs)

    def strong_compare(self):
        def native_backend(graph,staging,prefix,guide):
            self.calls.append((copy.deepcopy(graph),Path(staging).read_bytes(),guide))
            path=self.root/('native_'+str(len(self.calls))+'.png')
            with Image.open(staging) as im:im.resize((im.width*4,im.height*4)).save(path)
            return path
        return comparison.compare_strong(self.source,self.base,self.root/'strong',self.graph,native_backend,seed=123)

    def test_strong_preview_uses_same_original_seed_and_preserves_inputs(self):
        before={p:p.read_bytes() for p in (self.source,self.base)}
        result=self.strong_compare()
        self.assertEqual(self.calls[0][1],self.calls[1][1])
        self.assertIsNone(self.calls[0][2]);self.assertIsNone(self.calls[1][2])
        self.assertEqual(self.calls[0][0]['6']['inputs']['seed'],123)
        self.assertEqual(self.calls[1][0]['6'],self.calls[0][0]['6'])
        self.assertNotIn('detail_tone_merge',self.calls[0][0])
        self.assertIn('detail_tone_merge',self.calls[1][0])
        self.assertEqual(tuple(result['target']),(128,128))
        for p,data in before.items():self.assertEqual(p.read_bytes(),data)

    def test_strong_experiment_cannot_apply_even_with_passing_metrics_and_review(self):
        result=self.strong_compare();before=self.base.read_bytes()
        result['experimental']=False  # Kind guard must remain fail-closed too.
        metrics=result['candidates']['enhance']['metrics']
        metrics.update(warnings=[],recommendation='Review visually',fine_detail_gain=1,
                       worst_local_detail_loss=0,original_fidelity_delta=0)
        with self.assertRaisesRegex(ValueError,'preview-only'):
            comparison.apply_candidate(result,'enhance',self.source,self.base,self.root/'backups',shutil.copyfile,reviewed=True)
        self.assertEqual(self.base.read_bytes(),before)
        self.assertFalse((self.root/'backups').exists())

    def test_strong_preview_rejects_oversize_before_inference(self):
        Image.new('RGB',(512,512),(100,90,80)).save(self.source)
        Image.new('RGB',(2048,2048),(100,90,80)).save(self.base)
        with self.assertRaises(ValueError):self.strong_compare()
        self.assertFalse(self.calls)

    def test_independent_paths_same_seed_graph_reference_dimensions(self):
        original = {p: p.read_bytes() for p in (self.source, self.base, self.ref)}
        result = self.run_compare()
        self.assertEqual(len(self.calls), 2)
        self.assertNotEqual(self.calls[0][1], self.calls[1][1])
        self.assertEqual(self.calls[0][0], self.calls[1][0])
        self.assertEqual(self.calls[0][0]['6']['inputs']['seed'], 42)
        self.assertEqual(result['level'], 'Balanced')
        self.assertEqual(result['influence'], 'Balanced')
        self.assertEqual(tuple(result['target']), (128, 128))
        self.assertEqual(result['inputs']['reference']['sha256'], comparison.digest(self.ref))
        for p, before in original.items():
            self.assertEqual(before, p.read_bytes())
        self.assertTrue((Path(result['directory'])/'comparison.json').is_file())
        self.assertFalse(list(self.root.glob('backend*.png')))

    def test_negative_gain_cannot_apply_even_with_review(self):
        result = self.run_compare()
        before = self.base.read_bytes()
        result['candidates']['restore']['metrics']['fine_detail_gain'] = -0.442
        with self.assertRaisesRegex(ValueError, 'keep baseline'):
            comparison.apply_candidate(result, 'restore', self.source, self.base, self.root/'backups', shutil.copyfile, reviewed=True)
        self.assertEqual(before, self.base.read_bytes())
        self.assertFalse((self.root/'backups').exists())

    def passing_evidence(self):
        # Fixture for testing the commit guard, not a claim of perceptual gain.
        result = self.run_compare()
        m = result['candidates']['restore']['metrics']
        m.update(warnings=[], recommendation='Review visually', fine_detail_gain=0.2,
                 worst_local_detail_loss=0, original_fidelity_delta=0)
        return result

    def test_review_is_required_and_success_backs_up_exact_baseline(self):
        result = self.passing_evidence()
        self.assertTrue(comparison.apply_blockers(result, 'restore', self.source, self.base))
        previous = self.base.read_bytes()
        dump = self.source.read_bytes()
        backup = comparison.apply_candidate(result, 'restore', self.source, self.base,
            self.root/'backups', shutil.copyfile, reviewed=True)
        self.assertEqual(backup.read_bytes(), previous)
        self.assertEqual(self.base.read_bytes(), Path(result['candidates']['restore']['path']).read_bytes())
        self.assertEqual(self.source.read_bytes(), dump)

    def test_missing_nan_and_local_regression_evidence_fail_closed(self):
        result = self.passing_evidence()
        for value in (float('nan'), float('inf'), -0.44):
            result['candidates']['restore']['metrics']['fine_detail_gain'] = value
            self.assertTrue(comparison.apply_blockers(result, 'restore', self.source, self.base, reviewed=True))
        result = self.passing_evidence()
        result['candidates']['restore']['metrics']['worst_local_detail_loss'] = 0.02
        self.assertTrue(comparison.apply_blockers(result, 'restore', self.source, self.base, reviewed=True))
        self.assertTrue(comparison.apply_blockers({}, 'restore', self.source, self.base, reviewed=True))

    def test_changed_source_baseline_candidate_block_apply(self):
        for key in ('source', 'baseline', 'candidate'):
            result = self.passing_evidence()
            path = {'source': self.source, 'baseline': self.base,
                    'candidate': Path(result['candidates']['restore']['path'])}[key]
            before = path.read_bytes()
            path.write_bytes(before + b'changed')
            self.assertTrue(comparison.apply_blockers(result, 'restore', self.source, self.base, reviewed=True))
            path.write_bytes(before)

    def test_backup_race_is_rejected(self):
        result = self.passing_evidence()
        original_copy = shutil.copy2
        def race(src, dst):
            original_copy(src, dst)
            Image.new('RGB', (128, 128), (40, 40, 40)).save(self.base)
        with patch('material_comparison.shutil.copy2', side_effect=race):
            with self.assertRaises(ValueError):
                comparison.apply_candidate(result, 'restore', self.source, self.base,
                    self.root/'backups', lambda *_: self.fail('Should never commit'), reviewed=True)

    def test_oversize_baseline_allows_preview_but_never_apply(self):
        Image.new('RGB', (2048, 2048), (100, 100, 100)).save(self.base)
        before = self.base.read_bytes()
        result = self.run_compare()
        self.assertTrue(result['preview_only'])
        self.assertEqual(result['target'], (1024, 1024))
        self.assertIn('Preview resolution', '; '.join(comparison.apply_blockers(result, 'restore', self.source, self.base, reviewed=True)))
        self.assertEqual(before, self.base.read_bytes())

    def test_changed_aspect_or_fractional_scale_is_rejected(self):
        for size in ((128, 64), (127, 127)):
            Image.new('RGB', size, (100, 100, 100)).save(self.base)
            with self.assertRaises(ValueError):
                self.run_compare()
        self.assertEqual(self.calls, [])

    def test_alpha_and_backend_dimension_errors_preserve_output(self):
        before = self.base.read_bytes()
        def bad_backend(*args):
            dest = self.root/'bad.png'
            Image.new('RGBA', (128, 128), (100, 100, 100, 128)).save(dest)
            return dest
        with patch.object(self, 'backend', bad_backend):
            with self.assertRaises(ValueError):
                self.run_compare()
        def bad_size(*args):
            dest = self.root/'bad.png'
            Image.new('RGB', (64, 64), (100, 100, 100)).save(dest)
            return dest
        with patch.object(self, 'backend', bad_size):
            with self.assertRaisesRegex(ValueError, 'dimensions'):
                self.run_compare()
        self.assertEqual(self.base.read_bytes(), before)

    def test_second_backend_failure_has_no_applicable_pair(self):
        def fail_second(graph, staging, prefix, *_):
            if self.calls:
                raise RuntimeError('offline')
            return self.backend(graph, staging, prefix)
        with self.assertRaisesRegex(RuntimeError, 'offline'):
            comparison.compare(self.source, self.base, None, self.root/'lab', self.graph, fail_second)
        self.assertFalse(list((self.root/'lab').glob('*/comparison.json')))

    def test_identical_proposal_and_blur_are_rejected(self):
        for blur in (False, True):
            proposal = self.root/'proposal.png'
            with Image.open(self.base) as image:
                (image.filter(ImageFilter.GaussianBlur(2)) if blur else image.copy()).save(proposal)
            metrics = v2.synthesize_selective_preview(self.base, proposal, self.root/'selective.png', original_path=self.source)
            self.assertEqual(metrics['recommendation'], 'Keep baseline')
            self.assertTrue(metrics['warnings'])
            if blur:
                self.assertIn('Local fine-detail regression', metrics['warnings'])

    def test_tile_border_pixels_and_resolution_are_exact(self):
        proposal = self.root/'proposal.png'
        Image.new('RGB', (128, 128), (190, 80, 70)).save(proposal)
        dest = self.root/'candidate.png'
        v2.synthesize_selective_preview(self.base, proposal, dest, original_path=self.source)
        with Image.open(self.base) as b, Image.open(dest) as c:
            self.assertEqual(b.size, c.size)
            for box in ((0, 0, 128, 1), (0, 127, 128, 128), (0, 0, 1, 128), (127, 0, 128, 128)):
                self.assertEqual(b.crop(box).tobytes(), c.crop(box).tobytes())

    def test_measured_positive_fixture_still_requires_visual_review(self):
        rng = random.Random(20)
        vals = [110+rng.randint(-4, 4) for _ in range(128*128)]
        im = Image.new('RGB', (128, 128))
        im.putdata([(v, v, v) for v in vals])
        im.save(self.base)
        Image.new('RGB', (32, 32), (110, 110, 110)).save(self.source)
        def detail_backend(*_):
            dest = self.root/'backend.png'
            proposal = im.copy()
            detail = [rng.randint(-4, 4) for _ in vals]
            proposal.putdata([(v+d, v+d, v+d) for v, d in zip(vals, detail)])
            proposal.save(dest)
            return dest
        result = comparison.compare(self.source, self.base, None, self.root/'lab', self.graph, detail_backend)
        # Synthetic grain passes numerical checks; it is NOT recovered detail.
        self.assertEqual(result['candidates']['restore']['metrics']['recommendation'], 'Review visually')
        self.assertTrue(comparison.apply_blockers(result, 'restore', self.source, self.base))
        self.assertFalse(comparison.apply_blockers(result, 'restore', self.source, self.base, reviewed=True))

    def test_original_dump_cannot_be_apply_destination(self):
        with self.assertRaisesRegex(ValueError, 'must be different'):
            comparison.compare(self.source, self.source, None, self.root/'lab', self.graph, self.backend)


if __name__ == '__main__':
    unittest.main()
