import copy,json
from pathlib import Path
import unittest
from strong_believer_detail import build_graph,export_ui


class StrongDetailGraphTests(unittest.TestCase):
    def setUp(self):
        self.baseline=json.loads(Path('workflows/baselines/Strong_Believer_11.10.87_API.json').read_text())

    def test_release_graph_matches_tested_native_detail_variant(self):
        current=json.loads(Path('workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').read_text())
        self.assertEqual(current,build_graph())

    def test_sampling_models_and_native_hybrid_are_unchanged(self):
        before=copy.deepcopy(self.baseline);graph=build_graph(self.baseline)
        changed={'30:26','30:27','30:28','30:29'}
        for key in set(graph)-changed:self.assertEqual(graph[key],self.baseline[key],key)
        self.assertEqual(before,self.baseline)

    def test_final_output_has_both_native_detail_and_decoded_guidance(self):
        graph=build_graph()
        inputs=graph['30:26']['inputs']
        self.assertEqual(inputs['images.image0'],['12',0])
        self.assertEqual(inputs['images.image1'],['15:26',0])
        self.assertEqual(graph['4']['inputs']['images'],['30:26',0])
        self.assertEqual(graph['30:27']['inputs']['value'],1.1)

    def test_ablations_separate_vae_loss_from_native_hybrid(self):
        vae=build_graph(variant='vae_roundtrip');native=build_graph(variant='native_hybrid')
        self.assertEqual(vae['12']['inputs']['samples'],['5',0])
        self.assertEqual(native['4']['inputs']['images'],['15:26',0])
        with self.assertRaises(ValueError):build_graph(variant='unknown')

    def test_flat_ui_has_independent_shaders_and_valid_links(self):
        graph=build_graph();ui=export_ui(graph)
        nodes={node['id']:node for node in ui['nodes']}
        self.assertEqual(len(nodes),len(graph))
        shaders=[node for node in nodes.values() if node['type']=='GLSLShader']
        self.assertEqual(len(shaders),2)
        self.assertNotEqual(shaders[0]['widgets_values'][0],shaders[1]['widgets_values'][0])
        for link,origin,slot,target,port,kind in ui['links']:
            self.assertIn(link,nodes[origin]['outputs'][slot]['links'])
            self.assertEqual(nodes[target]['inputs'][port]['link'],link)
            self.assertEqual(nodes[target]['inputs'][port]['type'],kind)
