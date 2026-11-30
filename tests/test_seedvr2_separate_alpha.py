import json
from pathlib import Path
import unittest
from seedvr2_separate_alpha import build_separate_alpha_graph


class SeparateAlphaTests(unittest.TestCase):
    def test_legacy_alpha_nodes_and_settings_are_used_unchanged(self):
        path=Path('workflows/Faithful_Alpha_Workflow_API.json')
        before=path.read_bytes();legacy=json.loads(before)
        graph=build_separate_alpha_graph(path)
        remap={key:'1' if key=='1' else str(100+int(key)) for key in legacy}
        for key,node in legacy.items():
            if key in ('1','5'):continue
            self.assertEqual(graph[remap[key]]['class_type'],node['class_type'])
            for name,value in node['inputs'].items():
                expected=[remap[str(value[0])],value[1]] if isinstance(value,list) else value
                self.assertEqual(graph[remap[key]]['inputs'][name],expected)
        self.assertEqual(before,path.read_bytes())

    def test_final_composite_uses_seed_rgb_and_processed_alpha(self):
        graph=build_separate_alpha_graph()
        self.assertEqual(graph['122']['inputs']['image'],['11',0])
        self.assertEqual(graph['120']['inputs']['image'],['112',0])
        self.assertEqual(graph['121']['inputs']['mask'],['120',0])
        self.assertEqual(graph['122']['inputs']['alpha'],['121',0])
        self.assertEqual(graph['4']['inputs']['images'],['122',0])
        self.assertEqual(graph['123']['inputs']['images'],['112',0])

    def test_no_contour_or_reference_additions(self):
        graph=build_separate_alpha_graph()
        forbidden={'ImageBlur','GrowMask','ThresholdMask','MaskComposite','ControlNetApplyAdvanced'}
        self.assertFalse(forbidden.intersection(n['class_type'] for n in graph.values()))
        self.assertEqual(graph['6']['inputs']['seed'],42)
        self.assertEqual(graph['6']['inputs']['steps'],1)
        self.assertEqual(graph['6']['inputs']['cfg'],1.0)

    def test_post_mode_does_not_regenerate_or_filter_seed_rgb(self):
        graph=build_separate_alpha_graph(postprocess=True)
        self.assertFalse(any(n['class_type']=='KSampler' for n in graph.values()))
        self.assertEqual(graph['122']['inputs']['image'],['2',0])
        upscale=next(n for n in graph.values() if n['class_type']=='ImageUpscaleWithModel')
        self.assertEqual(upscale['inputs']['image'],['104',0])


if __name__=='__main__':unittest.main()
