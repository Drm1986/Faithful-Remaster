import unittest
from retro_recovery_workflow import build_graph
from texture_edge_guard import export_ui


class RetroWorkflowTests(unittest.TestCase):
    def test_rgb_has_one_native_model_pass_and_no_diffusion(self):
        graph=build_graph()
        self.assertEqual(graph['2']['inputs']['model_name'],'4x-UltraSharpV2.safetensors')
        self.assertEqual(graph['3']['inputs']['image'],['1',0])
        self.assertEqual(graph['10']['inputs']['image'],['3',0])
        self.assertNotIn('KSampler',[n['class_type'] for n in graph.values()])
        self.assertEqual(sum(n['class_type']=='ImageUpscaleWithModel' for n in graph.values()),1)

    def test_original_opacity_has_correct_inverse_mask_convention(self):
        graph=build_graph()
        self.assertEqual(graph['5']['inputs']['mask'],['1',1])
        self.assertEqual(graph['7']['inputs']['upscale_method'],'nearest-exact')
        self.assertEqual(graph['9']['inputs']['mask'],['8',0])
        self.assertEqual(graph['10']['inputs']['alpha'],['9',0])
        self.assertEqual(graph['4']['inputs']['images'],['10',0])

    def test_continuous_alpha_does_not_become_a_thresholded_mask(self):
        graph=build_graph(opacity='continuous')
        self.assertEqual(graph['7']['inputs']['upscale_method'],'bilinear')
        self.assertNotIn('ThresholdMask',[n['class_type'] for n in graph.values()])

    def test_sharp_variant_is_an_explicit_model_choice(self):
        graph=build_graph('4x-UltraSharpV2.safetensors')
        self.assertEqual(graph['2']['inputs']['model_name'],'4x-UltraSharpV2.safetensors')
        with self.assertRaises(ValueError):build_graph(opacity='auto')

    def test_native_ui_export_references_actual_nodes(self):
        graph=build_graph();ui=export_ui(graph)
        ids={str(n['id']) for n in ui['nodes']}
        self.assertEqual(ids,set(graph))
        for link in ui['links']:
            self.assertIn(str(link[1]),ids);self.assertIn(str(link[3]),ids)
