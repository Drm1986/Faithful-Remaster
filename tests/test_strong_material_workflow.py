import json
from pathlib import Path
import unittest
import strong_material_workflow as material
from rich_material_preview import export_ui


class StrongMaterialTests(unittest.TestCase):
    def test_uses_strong_baseline_without_pbrify(self):
        for scale in (4,8):
            graph=material.build_graph(scale)
            models=[n['inputs'].get('model_name','') for n in graph.values()]
            self.assertFalse(any('PBRify' in model for model in models))
            self.assertEqual(graph['material_13']['inputs']['model'],['11',0])
            expected=['material_base',0] if scale==8 else ['30:26',0]
            self.assertEqual(graph['material_composite']['inputs']['destination'],expected)
            self.assertEqual(graph['material_base_rgb']['inputs']['image'],expected)
            self.assertEqual(graph['material_17']['inputs']['image'],['material_base_rgb',0])
            self.assertEqual(graph['material_18']['inputs']['pixels'],['material_base_rgb',0])

    def test_mask_only_affects_final_rgb_not_original_alpha(self):
        graph=material.build_graph()
        self.assertEqual(graph['material_mask_image']['inputs']['mask'],['material_mask',1])
        self.assertEqual(graph['material_mask_resize']['inputs']['upscale_method'],'nearest-exact')
        self.assertEqual(graph['material_composite']['inputs']['mask'],['material_mask_target',0])
        self.assertEqual(graph['material_alpha_invert']['inputs']['mask'],['1',1])
        self.assertEqual(graph['material_rgba']['inputs']['image'],['material_composite',0])
        self.assertTrue(graph['4']['inputs']['filename_prefix'].startswith('Faithful_PREVIEW_ONLY/'))

    def test_graph_generation_does_not_modify_stable_workflow(self):
        path=material.ROOT/'workflows/Faithful_RGB_Workflow_API_Strong_Believer.json'
        before=path.read_bytes();graph=material.build_graph();graph['11']['inputs']['ckpt_name']='changed'
        self.assertEqual(path.read_bytes(),before)
        with self.assertRaises(ValueError):material.build_graph(16)

    def test_ui_export_preserves_dynamic_shader_input(self):
        graph={'1':dict(class_type='Load',inputs={}),
               '2':dict(class_type='Shader',inputs={'images.image0':['1',0],'shader':'test'})}
        schema={'Load':dict(input={},output=['IMAGE']),
                'Shader':dict(input={'required':{'shader':['STRING',{}]}},output=['IMAGE'])}
        ui=export_ui(graph,schema)
        self.assertEqual(len(ui['links']),1)
        self.assertEqual(ui['nodes'][1]['inputs'][0]['name'],'images.image0')
        self.assertEqual(ui['nodes'][0]['outputs'][0]['links'],[1])


if __name__=='__main__':unittest.main()
