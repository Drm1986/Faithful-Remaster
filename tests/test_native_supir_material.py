import unittest
import native_supir_material as native
import strong_material_workflow as material


class NativeSupirMaterialTests(unittest.TestCase):
    def test_native_route_excludes_legacy_wrapper_and_second_controlnet(self):
        graph=native.build_graph()
        kinds={n['class_type'] for n in graph.values()}
        self.assertIn('SUPIRApply',kinds)
        self.assertIn('ModelPatchLoader',kinds)
        self.assertFalse(any(kind.startswith('SUPIR_') for kind in kinds))
        self.assertEqual(graph['material_19']['inputs']['model'],['native_supir_apply',0])
        self.assertEqual(graph['material_19']['inputs']['positive'],['material_14',0])
        self.assertNotIn('material_17',graph)

    def test_crop_mask_alignment_and_original_protected_baseline(self):
        graph=native.build_graph();before=material.build_graph(8)
        crop=graph['material_context']['inputs'];mask=graph['material_context_mask']['inputs']
        self.assertEqual({k:crop[k] for k in ('width','height','x','y')},
                         {k:mask[k] for k in ('width','height','x','y')})
        self.assertEqual(graph['material_composite']['inputs']['destination'],before['material_composite']['inputs']['destination'])
        self.assertEqual(graph['material_alpha_invert'],before['material_alpha_invert'])
        self.assertEqual(graph['material_rgba'],before['material_rgba'])
        self.assertEqual(graph['native_supir_apply']['inputs']['image'],['material_context',0])
        self.assertTrue(graph['4']['inputs']['filename_prefix'].startswith('Faithful_PREVIEW_ONLY/'))

    def test_full_frame_and_offset_roi_preserve_coordinates(self):
        full=native.build_graph(4,roi=None,material_kind='generic')
        self.assertNotIn('material_context',full)
        self.assertEqual(full['native_supir_apply']['inputs']['image'],['material_base_rgb',0])
        self.assertEqual(full['material_composite']['inputs']['mask'],['material_mask_target',0])
        self.assertEqual(full['material_alpha_resize']['inputs']['scale_by'],4.0)
        offset=native.build_graph(roi=(64,128,512,512),material_kind='stone')
        self.assertEqual(offset['material_context']['inputs']['x'],64)
        self.assertEqual(offset['material_context_mask']['inputs']['y'],128)
        self.assertEqual(offset['material_composite']['inputs']['x'],64)
        self.assertEqual(offset['material_composite']['inputs']['y'],128)
        with self.assertRaises(ValueError):native.build_graph(roi=(-8,0,512,512))
        with self.assertRaises(ValueError):native.build_graph(material_kind='unknown')


if __name__=='__main__':unittest.main()
