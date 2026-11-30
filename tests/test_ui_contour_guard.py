import unittest
from pathlib import Path
import tempfile
from PIL import Image,ImageDraw,ImageChops
from ui_contour_guard import inspect_pair,clean_ui_contour,contour_report,postprocess_graph,full_seedvr2_graph
from texture_edge_guard import export_ui


class UIContourTests(unittest.TestCase):
    def setUp(self):
        folder=Path('tests/.tmp').resolve();folder.mkdir(parents=True,exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(dir=folder)
        assert Path(self.tmp.name).resolve().is_relative_to(folder)
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.source,self.seed,self.dest,self.mask=[self.root/(n+'.png') for n in ('source','seed','candidate','mask')]
        image=Image.new('RGBA',(32,32),(100,50,0,0))
        ImageDraw.Draw(image).rectangle((4,4,27,27),fill=(240,210,0,255));image.save(self.source)
        generated=Image.new('RGBA',(128,128),(245,190,0,255))
        ImageDraw.Draw(generated).rectangle((48,42,80,87),fill=(250,0,0,255))
        generated.putalpha(image.getchannel('A').resize(generated.size,Image.Resampling.LANCZOS));generated.save(self.seed)

    def test_protected_material_and_label_remain_exact(self):
        before=self.seed.read_bytes();source_before=self.source.read_bytes()
        clean_ui_contour(self.source,self.seed,self.dest,self.mask)
        report=contour_report(self.source,self.seed,self.dest,self.mask,(48,42,81,88))
        self.assertTrue(report['diagnostic_contract_passed'])
        self.assertTrue(report['identity_roi_rgb_exact'])
        self.assertEqual(report['max_interior_rgb_delta'],0)
        self.assertEqual(before,self.seed.read_bytes());self.assertEqual(source_before,self.source.read_bytes())
        self.assertLess(report['candidate_faint_alpha_pixels'],report['original_seed_faint_alpha_pixels'])

    def test_soft_alpha_effects_and_opaque_images_are_rejected(self):
        for alpha in (128,255):
            Image.new('RGBA',(32,32),(255,150,10,alpha)).save(self.source)
            with self.assertRaisesRegex(ValueError,'binary source'):
                inspect_pair(self.source,self.seed)

    def test_mismatched_mapping_and_in_place_write_rejected(self):
        Image.new('RGBA',(128,64),(255,200,0,255)).save(self.seed)
        with self.assertRaises(ValueError):inspect_pair(self.source,self.seed)
        with self.assertRaises(ValueError):clean_ui_contour(self.source,self.seed,self.source)

    def test_native_graph_filters_candidate_not_low_res_source_rgb(self):
        graph=postprocess_graph()
        self.assertEqual(graph['27']['inputs']['image'],['2',0])
        self.assertEqual(graph['28']['inputs']['destination'],['2',0])
        self.assertEqual(graph['20']['inputs']['mask'],['1',1])
        self.assertEqual(graph['22']['inputs']['upscale_method'],'bilinear')
        self.assertEqual(graph['38']['inputs']['alpha'],['37',0])

    def test_native_sigma_uses_normalized_kernel_units(self):
        graph=postprocess_graph()
        for node,pixel_sigma in (('27',0.7),('29',1.5)):
            settings=graph[node]['inputs']
            self.assertAlmostEqual(settings['sigma']*settings['blur_radius'],pixel_sigma)

    def test_full_graph_has_one_model_path_and_separate_source_alpha(self):
        graph=full_seedvr2_graph()
        self.assertEqual(sum(n['class_type']=='KSampler' for n in graph.values()),1)
        self.assertEqual(graph['2']['inputs']['image'],['15',0])
        self.assertEqual(graph['27']['inputs']['image'],['11',0])
        self.assertEqual(graph['4']['inputs']['images'],['38',0])

    def test_export_converted_dimension_widgets_have_links(self):
        ui=export_ui(postprocess_graph())
        node=next(n for n in ui['nodes'] if n['id']==32)
        self.assertEqual({n['widget']['name'] for n in node['inputs']},{'width','height'})


if __name__=='__main__':unittest.main()
