import copy
import json
import unittest
from separate_alpha_workflow import ALPHA_PATH, attach


class SharedAlphaTests(unittest.TestCase):
    def test_existing_alpha_nodes_are_unchanged_and_rgb_graph_is_not_mutated(self):
        graph={'1':{'class_type':'LoadImage','inputs':{'image':'source.png'}},
               '2':{'class_type':'ExampleRGB','inputs':{'image':['1',0],'strength':0.42}},
               '4':{'class_type':'SaveImage','inputs':{'images':['2',0],'filename_prefix':'test'}}}
        before=copy.deepcopy(graph);alpha_before=ALPHA_PATH.read_bytes()
        result=attach(graph)
        self.assertEqual(graph,before)
        self.assertEqual(result['2'],before['2'])
        alpha=json.loads(alpha_before)
        for key,node in alpha.items():
            if key in ('1','5'):continue
            expected=copy.deepcopy(node)
            for field,value in expected['inputs'].items():
                if isinstance(value,list):
                    expected['inputs'][field]=['1' if value[0]=='1' else 'separate_alpha_'+value[0],value[1]]
            self.assertEqual(result['separate_alpha_'+key],expected)
        self.assertEqual(result['separate_alpha_join']['inputs']['image'],['2',0])
        self.assertEqual(result['4']['inputs']['images'],['separate_alpha_join',0])
        self.assertEqual(ALPHA_PATH.read_bytes(),alpha_before)
