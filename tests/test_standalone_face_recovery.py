import unittest
import standalone_face_recovery as workflow


class StandaloneRecoveryTests(unittest.TestCase):
    def test_both_outputs_share_rgb_base_and_original_alpha(self):
        graph=workflow.build_graph()
        self.assertEqual(graph['10']['inputs']['image'],['3',0])
        self.assertEqual(graph['21']['inputs']['image1'],['3',0])
        self.assertEqual(graph['10']['inputs']['alpha'],graph['22']['inputs']['alpha'])
        self.assertEqual(graph['7']['inputs']['upscale_method'],'bilinear')
        self.assertEqual(workflow.build_graph('cutout')['7']['inputs']['upscale_method'],'nearest-exact')
        self.assertEqual(graph['18']['inputs']['seed'],42)
        self.assertEqual(graph['21']['inputs']['blend_factor'],.15)
        self.assertEqual(graph['16']['inputs']['image'],['24',0])
        self.assertEqual(graph['24']['inputs']['image'],['23',0])
        self.assertEqual(graph['23']['inputs']['image'],['1',0])

    def test_pure_sr_branch_has_no_diffusion_dependency(self):
        graph=workflow.build_graph();seen=set()
        def visit(key):
            seen.add(key)
            for value in graph[key]['inputs'].values():
                if isinstance(value,list) and str(value[0]) not in seen:visit(str(value[0]))
        visit('4')
        kinds={graph[key]['class_type'] for key in seen}
        self.assertIn('ImageUpscaleWithModel',kinds)
        self.assertNotIn('KSampler',kinds);self.assertNotIn('ControlNetApplyAdvanced',kinds)

    def test_importable_ui_links_and_fixed_sampler_widgets(self):
        graph=workflow.build_graph();ui=workflow.export_ui(graph);nodes={n['id']:n for n in ui['nodes']}
        for number,origin,slot,dest,input_slot,kind in ui['links']:
            self.assertEqual(nodes[origin]['outputs'][slot]['type'],kind)
            self.assertEqual(nodes[dest]['inputs'][input_slot]['link'],number)
            self.assertIn(number,nodes[origin]['outputs'][slot]['links'])
        self.assertEqual(nodes[18]['widgets_values'],[42,'fixed',1,4.0,'euler','karras',.08])
        self.assertEqual({n['id'] for n in ui['nodes'] if n['type']=='SaveImage'},{4,30})

