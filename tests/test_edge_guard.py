import unittest
import tempfile
from pathlib import Path
from PIL import Image,ImageChops
from texture_edge_guard import build_guarded_graph,export_ui,edge_report,quality_report


class EdgeGuardTests(unittest.TestCase):
    def test_wrap_graph_matches_modulo_pixels_including_corners(self):
        # Evaluate just the native pre-context branch, independent of SeedVR2.
        width,height,p=24,16,8
        src=Image.new('RGB',(width,height))
        src.putdata([(x,y,(x+y)%256) for y in range(height) for x in range(width)])
        g=build_guarded_graph(width,height,mode='repeat',context=p,border=2,feather=3)
        memo={'1':src}
        def evaluate(key):
            if key in memo:return memo[key]
            node=g[key];v=node['inputs'];kind=node['class_type']
            if kind=='ImagePadForOutpaint':
                image=Image.new('RGB',(width+2*p,height+2*p),(128,128,128));image.paste(src,(p,p))
            elif kind=='ImageCrop':
                image=evaluate(str(v['image'][0])).crop((v['x'],v['y'],v['x']+v['width'],v['y']+v['height']))
            elif kind=='ImageCompositeMasked':
                image=evaluate(str(v['destination'][0])).copy()
                image.paste(evaluate(str(v['source'][0])),(v['x'],v['y']))
            else:raise AssertionError(kind)
            memo[key]=image;return image
        actual=evaluate(str(g['2']['inputs']['image'][0]))
        for y in range(height+2*p):
            for x in range(width+2*p):
                self.assertEqual(actual.getpixel((x,y)),src.getpixel(((x-p)%width,(y-p)%height)))
        self.assertEqual(g['12']['inputs'],{'image':['11',0],'width':width*4,'height':height*4,'x':p*4,'y':p*4})

    def test_border_mode_does_not_wrap_an_atlas_implicitly(self):
        graph=build_guarded_graph(256,128)
        self.assertEqual(graph['2']['inputs']['image'],['1',0])
        self.assertNotIn('20',graph)
        self.assertEqual(graph['12']['inputs']['x'],0)

    def test_uv_mask_is_required_for_atlas(self):
        with self.assertRaisesRegex(ValueError,'explicit UV'):
            build_guarded_graph(256,256,mode='atlas')
        graph=build_guarded_graph(256,256,mode='atlas',uv_mask=True)
        self.assertEqual(graph['60']['inputs']['mask'],['50',0])
        self.assertEqual(graph['49']['inputs']['mask'],['48',0])
        self.assertEqual(graph['50']['inputs']['operation'],'multiply')
        self.assertEqual(graph['47']['inputs']['upscale_method'],'nearest-exact')

    def test_guard_mask_leaves_exact_outer_band_and_soft_interior_transition(self):
        graph=build_guarded_graph(64,64,border=16,feather=32)
        # Native mask is a zero background with a feathered inset foreground.
        self.assertEqual(graph['42']['inputs'],{'value':0.0,'width':256,'height':256})
        self.assertEqual(graph['43']['inputs']['width'],224)
        self.assertEqual(graph['45']['inputs']['x'],16)
        self.assertEqual(graph['44']['inputs']['left'],32)
        self.assertEqual(graph['4']['inputs']['images'],['60',0])

    def test_invalid_geometry_is_rejected(self):
        for kwargs in ({'border':512},{'feather':600},{'mode':'repeat','context':7},{'mode':'repeat','context':136}):
            with self.assertRaises(ValueError):build_guarded_graph(256,256,**kwargs)

    def test_ui_links_and_outputs_reference_real_native_nodes(self):
        graph=build_guarded_graph(128,128,mode='repeat',uv_mask=True)
        ui=export_ui(graph);ids={n['id'] for n in ui['nodes']}
        for _,origin,slot,target,target_slot,_ in ui['links']:
            self.assertIn(origin,ids);self.assertIn(target,ids)
        self.assertEqual(len(ids),len(graph))
        self.assertEqual(next(n for n in ui['nodes'] if n['id']==6)['widgets_values'][0:2],[42,'fixed'])

    def test_edge_report_detects_regression_and_preserved_mip_seams(self):
        folder=Path('tests/.tmp').resolve();folder.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            assert Path(tmp).resolve().is_relative_to(folder)
            base=Image.new('RGB',(128,128),(90,90,90));candidate=base.copy()
            candidate.paste((130,100,70),(32,32,96,96))
            b,c=Path(tmp)/'b.png',Path(tmp)/'c.png';base.save(b);candidate.save(c)
            report=edge_report(b,c,16)
            self.assertTrue(report['edge_pixels_exact'])
            for mip in report['box_mip_seams'][:5]:
                self.assertEqual(mip['baseline_seam'],mip['candidate_seam'])
            candidate.putpixel((0,70),(100,90,90));candidate.save(c)
            self.assertFalse(edge_report(b,c,16)['edge_pixels_exact'])

    def test_preserved_edges_do_not_approve_blurred_interior(self):
        import random
        from PIL import ImageFilter
        folder=Path('tests/.tmp').resolve();folder.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            assert Path(tmp).resolve().is_relative_to(folder)
            rng=random.Random(50)
            base=Image.new('RGB',(128,128));base.putdata([(v,v,v) for v in [rng.randint(80,150) for _ in range(128*128)]])
            raw=base.filter(ImageFilter.GaussianBlur(3));mask=Image.new('L',base.size,0);mask.paste(255,(16,16,112,112))
            candidate=Image.composite(raw,base,mask)
            paths=[Path(tmp)/(name+'.png') for name in ('base','raw','candidate','mask')]
            for image,path in zip((base,raw,candidate,mask),paths):image.save(path)
            self.assertTrue(edge_report(paths[0],paths[2],16)['edge_pixels_exact'])
            quality=quality_report(*paths)
            self.assertEqual(quality['recommendation'],'Keep baseline')
            self.assertGreater(quality['worst_local_detail_loss'],0)


if __name__=='__main__':unittest.main()
