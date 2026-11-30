import tempfile
from pathlib import Path
import unittest
from PIL import Image,ImageChops,ImageStat
from source_detail_projection import recover

TEST_ROOT=Path(__file__).resolve().parent/'.tmp'
TEST_ROOT.mkdir(exist_ok=True)


class SourceProjectionTests(unittest.TestCase):
    def test_exact_source_control_is_unchanged(self):
        with tempfile.TemporaryDirectory(dir=TEST_ROOT) as directory:
            p=Path(directory);source=Image.new('RGBA',(8,8),(100,150,200,255))
            source.putpixel((3,4),(50,70,90,255));source.save(p/'source.png')
            source.resize((32,32),Image.Resampling.NEAREST).save(p/'baseline.png')
            before=(p/'source.png').read_bytes();baseline=(p/'baseline.png').read_bytes()
            recover(p/'source.png',p/'baseline.png',p/'result.png')
            with Image.open(p/'result.png') as result,Image.open(p/'baseline.png') as control:
                self.assertIsNone(ImageChops.difference(result.convert('RGB'),control.convert('RGB')).getbbox())
            self.assertEqual((p/'source.png').read_bytes(),before)
            self.assertEqual((p/'baseline.png').read_bytes(),baseline)

    def test_recovers_source_grid_contrast_with_bounded_changes(self):
        with tempfile.TemporaryDirectory(dir=TEST_ROOT) as directory:
            p=Path(directory);source=Image.new('RGB',(16,16))
            source.putdata([(100+((x//2+y//2)%2)*40,)*3 for y in range(16) for x in range(16)])
            source.save(p/'source.png');baseline=Image.new('RGB',(64,64),(120,120,120));baseline.save(p/'baseline.png')
            recover(p/'source.png',p/'baseline.png',p/'result.png')
            with Image.open(p/'result.png') as result:
                before=sum(ImageStat.Stat(ImageChops.difference(baseline.resize(source.size,Image.Resampling.BOX),source)).mean)
                after=sum(ImageStat.Stat(ImageChops.difference(result.convert('RGB').resize(source.size,Image.Resampling.BOX),source)).mean)
                self.assertLess(after,before/2)
                self.assertLessEqual(max(high for low,high in ImageChops.difference(result.convert('RGB'),baseline).getextrema()),32)
                self.assertEqual(result.getchannel('A').getextrema(),(255,255))

    def test_rejects_overwrite_transparency_and_wrong_scale(self):
        with tempfile.TemporaryDirectory(dir=TEST_ROOT) as directory:
            p=Path(directory);Image.new('RGBA',(8,8),(50,50,50,100)).save(p/'source.png')
            Image.new('RGB',(32,32),(50,50,50)).save(p/'baseline.png')
            with self.assertRaises(ValueError):recover(p/'source.png',p/'baseline.png',p/'source.png')
            with self.assertRaises(ValueError):recover(p/'source.png',p/'baseline.png',p/'baseline.png')
            with self.assertRaises(ValueError):recover(p/'source.png',p/'baseline.png',p/'out.png')
            Image.new('RGB',(8,8),(50,50,50)).save(p/'source.png')
            Image.new('RGB',(24,32),(50,50,50)).save(p/'baseline.png')
            with self.assertRaises(ValueError):recover(p/'source.png',p/'baseline.png',p/'out.png')


if __name__=='__main__':unittest.main()
