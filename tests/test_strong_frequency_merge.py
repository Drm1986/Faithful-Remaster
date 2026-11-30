import json
import unittest
import strong_frequency_merge as merge


class StrongFrequencyTests(unittest.TestCase):
    def test_only_merge_routing_changes_and_stable_file_is_immutable(self):
        path=merge.ROOT/'workflows/Faithful_RGB_Workflow_API_Strong_Believer.json'
        before=path.read_bytes();baseline=json.loads(before)
        for mode in ('tone_only','native_only'):
            graph=merge.build_graph(mode)
            for key,node in baseline.items():
                if key not in ('4','5','30:26'):self.assertEqual(graph[key],node)
            self.assertEqual(graph['6'],baseline['6'])
            self.assertEqual(graph['30:26']['inputs']['fragment_shader'],baseline['30:26']['inputs']['fragment_shader'])
        self.assertEqual(path.read_bytes(),before)

    def test_boundary_reference_is_the_unmodified_legacy_merge(self):
        graph=merge.build_graph()
        self.assertEqual(graph['detail_tone_merge']['inputs']['images.image2'],['15:26',0])
        self.assertEqual(graph['detail_tone_merge']['inputs']['images.image0'],['2',0])
        self.assertEqual(graph['5']['inputs']['pixels'],['detail_tone_merge',0])
        self.assertEqual(graph['30:26']['inputs']['images.image1'],['detail_tone_merge',0])
        with self.assertRaises(ValueError):merge.build_graph('unknown')


if __name__=='__main__':unittest.main()
