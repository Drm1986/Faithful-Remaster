import tempfile
from pathlib import Path
import unittest
from PIL import Image,ImageDraw
import texture_core as core
import texture_stencil as stencil


class StencilTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir='tests/.tmp');self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name);self.source=root/'source.png';self.output=root/'output.png'
        mask=Image.new('L',(32,32));draw=ImageDraw.Draw(mask)
        draw.rectangle((4,8,16,24),fill=255);draw.ellipse((20,5,28,13),outline=255,width=2)
        for y in range(10,18):mask.putpixel((3,y),100)
        Image.merge('RGBA',(mask,mask,mask,mask)).save(self.source)
        self.profile={'id':'fruitful_seed','api_path':str(Path('workflows/Faithful_RGB_Workflow_API_Fruitful_Seed.json').resolve()),'save_node':'4'}

    def detect(self):
        return stencil.detect(self.source,self.profile,core.surface_for_profile(self.profile,core.transparency_info(self.source)))

    def test_white_premultiplied_glyph_is_recognized_without_semantic_names(self):
        self.assertEqual(self.detect()['encoding'],'premultiplied')

    def test_reconstruction_is_driven_by_actual_processed_mask_only(self):
        with Image.open(self.source) as image:mask=image.getchannel('A').resize((128,128),Image.Resampling.BILINEAR)
        mask.convert('RGB').save(self.output)
        stencil.compose(self.output,self.detect())
        self.assertTrue(stencil.validate(self.output,self.detect()))
        with Image.open(self.output) as image:
            self.assertEqual(image.getchannel('A').tobytes(),mask.tobytes())
            self.assertEqual(image.getchannel('R').tobytes(),mask.tobytes())

    def test_processed_mask_is_retained_with_source_and_after_rgba_recomposition(self):
        with Image.open(self.source) as image:mask=image.getchannel('A').resize((128,128),Image.Resampling.BICUBIC)
        mask.convert('RGB').save(self.output)
        for encoding in ('straight','premultiplied'):
            mask.convert('RGB').save(self.output)
            contract={'encoding':encoding}
            stencil.compose(self.output,contract,source=self.source)
            stencil.compose(self.output,contract,source=self.source,from_rgba=True)
            with Image.open(self.output) as image:
                self.assertEqual(image.getchannel('A').tobytes(),mask.tobytes())
                expected=mask if encoding=='premultiplied' else Image.new('L',mask.size,255)
                self.assertEqual(image.getchannel('R').tobytes(),expected.tobytes())
            self.assertTrue(stencil.validate(self.output,contract))

    def test_processed_stencil_rule_is_general_across_names_sizes_and_encodings(self):
        for size,name in (((16,16),'hud.png'),((32,55),'arbitrary.png'),((64,64),'symbols.png')):
            for encoding in ('straight','premultiplied'):
                with self.subTest(size=size,encoding=encoding):
                    source=self.source.parent/name
                    mask=Image.new('L',size,0)
                    d=ImageDraw.Draw(mask);d.rectangle((3,3,size[0]-4,size[1]-4),fill=255)
                    for y in range(3,size[1]-3):mask.putpixel((2,y),100)
                    color=mask if encoding=='premultiplied' else Image.new('L',size,255)
                    Image.merge('RGBA',(color,color,color,mask)).save(source)
                    for pid in ('strong_believer','fruitful_seed'):
                        profile=dict(self.profile,id=pid,alpha_policy='workflow')
                        surface=core.surface_for_profile(profile,core.transparency_info(source))
                        contract=stencil.detect(source,profile,surface)
                        self.assertEqual(contract['encoding'],encoding)
                        self.assertEqual(core.alpha_route(profile,surface)['mode'],'processed-workflow')
                        target=(size[0]*4,size[1]*4)
                        processed=mask.resize(target,Image.Resampling.BICUBIC)
                        processed.convert('RGB').save(self.output)
                        stencil.compose(self.output,contract,source=source)
                        stencil.compose(self.output,contract,source=source,from_rgba=True)
                        with Image.open(self.output) as result:
                            self.assertEqual(result.getchannel('A').tobytes(),processed.tobytes())

    def test_mask_only_graph_cannot_submit_diffusion_or_new_letters(self):
        graph=stencil.alpha_only_workflow(self.profile)
        classes=[node['class_type'] for node in graph.values()]
        self.assertNotIn('KSampler',classes);self.assertNotIn('UNETLoader',classes)
        self.assertEqual(graph['4']['inputs']['images'],['112',0])
        self.assertEqual(graph['110']['inputs']['model_name'],'4x-UltraSharpV2.safetensors')

    def test_colored_or_shaded_letters_do_not_enter_white_stencil_route(self):
        with Image.open(self.source) as image:
            image.putpixel((8,12),(255,190,40,255));image.save(self.source)
        self.assertIsNone(self.detect())

    def test_explicit_effect_and_other_profile_are_not_changed(self):
        surface=core.transparency_info(self.source,'Effect / Glow')
        self.assertIsNone(stencil.detect(self.source,self.profile,surface))
        self.assertIsNone(stencil.detect(self.source,{'id':'midway'},core.transparency_info(self.source)))

    def test_rgb_holes_cannot_hide_in_an_otherwise_valid_alpha_cache(self):
        with Image.open(self.source) as image:
            image.putpixel((8,12),(0,0,0,255));image.save(self.output)
        with self.assertRaisesRegex(ValueError,'RGB no longer matches'):
            stencil.validate(self.output,{'encoding':'premultiplied'})

    def test_straight_white_opacity_encoding_is_preserved(self):
        with Image.open(self.source) as image:
            alpha=image.getchannel('A')
            image=Image.new('RGB',image.size,'white');image.putalpha(alpha);image.save(self.source)
        contract=self.detect()
        self.assertEqual(contract['encoding'],'straight')
        alpha.convert('RGB').save(self.output)
        stencil.compose(self.output,contract)
        with Image.open(self.output) as image:
            self.assertEqual(image.getchannel('R').getextrema(),(255,255))
            self.assertEqual(image.getchannel('A').tobytes(),alpha.tobytes())

    def test_binary_white_mask_does_not_invent_an_opacity_encoding(self):
        with Image.open(self.source) as image:
            alpha=image.getchannel('A').point(lambda v:255 if v>=128 else 0)
            Image.merge('RGBA',(alpha,alpha,alpha,alpha)).save(self.source)
        self.assertIsNone(self.detect())
