import unittest
from PIL import Image
from texture_repeat_preview import repeat_image,display_image,seam_profile


class RepeatPreviewTests(unittest.TestCase):
    def test_rectangular_rgba_quadrants_are_exact_and_input_unchanged(self):
        source=Image.new('RGBA',(3,2));source.putdata([(x*30,y*80,100,x*40) for y in range(2) for x in range(3)])
        before=source.tobytes();result=repeat_image(source)
        self.assertEqual(result.size,(6,4))
        for y in (0,2):
            for x in (0,3):self.assertEqual(result.crop((x,y,x+3,y+2)).tobytes(),before)
        self.assertEqual(source.tobytes(),before)

    def test_fit_repeat_is_bounded_and_native_view_keeps_pixel_scale(self):
        source=Image.new('RGB',(256,128),(10,20,30))
        fitted=display_image(source,(300,200),repeated=True)
        self.assertLessEqual(fitted.width,300);self.assertLessEqual(fitted.height,200)
        native=display_image(source,(300,200),actual=True,repeated=True)
        self.assertEqual(native.size,(512,256))
        self.assertEqual(native.crop((0,0,256,128)).tobytes(),source.tobytes())
        with self.assertRaises(ValueError):repeat_image(source,4)

    def test_repeat_native_memory_guard_precedes_allocation(self):
        source=Image.new('RGB',(2049,2049))
        with self.assertRaisesRegex(ValueError,'too large'):display_image(source,(400,400),actual=True,repeated=True)

    def test_minification_can_reveal_seam_change_hidden_by_exact_outer_pixels(self):
        base=Image.new('RGB',(16,16),(100,100,100));candidate=base.copy()
        for y in range(1,15):candidate.putpixel((1,y),(200,200,200))
        before=seam_profile(base);after=seam_profile(candidate)
        self.assertEqual(after[0]['horizontal_edge_mae'],before[0]['horizontal_edge_mae'])
        self.assertGreater(after[1]['horizontal_edge_mae'],before[1]['horizontal_edge_mae'])
        with self.assertRaises(ValueError):seam_profile(Image.new('RGBA',(4,4),(100,100,100,10)))


if __name__=='__main__':unittest.main()
