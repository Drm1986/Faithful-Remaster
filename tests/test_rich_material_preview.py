import unittest
import rich_material_preview as preview


class RichPreviewTests(unittest.TestCase):
    def test_native_sr_has_no_diffusion(self):
        for model in preview.MODELS:
            graph=preview.build_graph(model)
            self.assertFalse(any(n['class_type']=='KSampler' for n in graph.values()))
            self.assertEqual(graph['7']['inputs']['scale_by'],4.0)

    def test_rich_8x_refines_at_target_resolution(self):
        graph=preview.build_graph(route='rich',scale=8)
        self.assertEqual(graph['18']['inputs']['pixels'],['11',0])
        self.assertEqual(graph['17']['inputs']['image'],['11',0])
        self.assertEqual(graph['7']['inputs']['scale_by'],8.0)
        self.assertEqual(graph['19']['inputs']['seed'],preview.SEED)
        self.assertEqual(graph['10']['inputs']['image'],['20',0])

    def test_supir_and_alpha_are_independent(self):
        graph=preview.build_graph(route='supir',scale=8)
        self.assertEqual(graph['13']['inputs']['supir_model'],'SUPIR-v0F_fp16.safetensors')
        self.assertEqual(graph['6']['inputs']['mask'],['5',0])
        self.assertEqual(graph['5']['inputs']['mask'],['1',1])
        self.assertEqual(graph['10']['inputs']['alpha'],['9',0])
        self.assertEqual(graph['17']['inputs']['seed'],preview.SEED)

    def test_no_misleading_native_8x(self):
        with self.assertRaises(ValueError):preview.build_graph(scale=8)

    def test_balanced_keeps_native_rgb_and_independent_alpha(self):
        for scale,base in ((4,'3'),(8,'11')):
            graph=preview.build_graph(route='rich_balanced',scale=scale)
            self.assertEqual(graph['21']['inputs']['image1'],[base,0])
            self.assertEqual(graph['21']['inputs']['image2'],['20',0])
            self.assertEqual(graph['21']['inputs']['blend_factor'],0.35)
            self.assertLess(graph['19']['inputs']['denoise'],preview.build_graph(route='rich',scale=scale)['19']['inputs']['denoise'])
            self.assertEqual(graph['10']['inputs']['image'],['21',0])
            self.assertEqual(graph['10']['inputs']['alpha'],['9',0])
            self.assertEqual(graph['7']['inputs']['scale_by'],float(scale))


if __name__=='__main__':unittest.main()
