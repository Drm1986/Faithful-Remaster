import unittest
import strong_native_clarity as clarity


class NativeClarityTests(unittest.TestCase):
    def test_preserves_strong_model_and_keeps_all_opacity_source_driven(self):
        graph=clarity.build_graph()
        self.assertEqual(graph['2']['inputs']['model_name'],'4x-UltraSharpV2.safetensors')
        self.assertEqual(graph['11']['inputs']['upscale_model'],['2',0])
        self.assertEqual(graph['13']['inputs']['image'],['6',0])
        self.assertEqual(graph['13']['inputs']['scale_by'],8.0)
        self.assertEqual(graph['16']['inputs']['alpha'],graph['22']['inputs']['alpha'])
        self.assertFalse(any(n['class_type'] in ('KSampler','ControlNetApplyAdvanced','CheckpointLoaderSimple') for n in graph.values()))

    def test_4x_baseline_is_unmodified_and_enhancement_is_separate(self):
        graph=clarity.build_graph()
        self.assertEqual(graph['10']['inputs']['image'],['3',0])
        self.assertEqual(graph['16']['inputs']['image'],['12',0])
        self.assertEqual(graph['22']['inputs']['image'],['18',0])
        self.assertEqual(graph['18']['inputs']['images.image0'],['24',0])
        self.assertEqual(graph['18']['inputs']['images.image1'],['12',0])
        self.assertEqual(graph['24']['inputs']['image'],['3',0])
        self.assertEqual(graph['21']['inputs']['value'],.025)
        self.assertEqual(clarity.build_graph('cutout')['13']['inputs']['upscale_method'],'nearest-exact')
