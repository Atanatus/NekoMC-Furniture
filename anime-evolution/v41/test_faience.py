import io,unittest
from PIL import Image
from build_v41 import S,P,render,verify_mosaic,arrow_profile,canonical
class CeramicTests(unittest.TestCase):
 def setUp(self):self.images={n:render(n) for n in S}
 def test_mosaics(self):
  for n,a in self.images.items():
   if n!='magenta':verify_mosaic(a)
 def test_broken_seam(self):
  a=self.images['white'];a.putpixel((63,4),(1,2,3))
  with self.assertRaises(AssertionError):verify_mosaic(a)
 def test_symmetry_not_rotation(self):
  with self.assertRaises(AssertionError):verify_mosaic(Image.new('RGB',(64,64),'white'))
 def test_arrow(self):
  for scale in (64,16):self.assertTrue(arrow_profile(self.images['magenta'],scale))
 def test_upside_down(self):
  a=self.images['magenta'].transpose(Image.Transpose.ROTATE_180)
  with self.assertRaises(AssertionError):arrow_profile(a,16)
 def test_sideways(self):
  a=self.images['magenta'].transpose(Image.Transpose.ROTATE_270)
  with self.assertRaises(AssertionError):arrow_profile(a,64)
 def test_canonical(self):
  c=canonical();self.assertEqual(len(c),16)
  for n,a in self.images.items():
   im=Image.open(io.BytesIO(c[P+'textures/block/'+n+'_glazed_terracotta.png']));self.assertEqual(im.mode,'RGB');self.assertEqual(im.tobytes(),a.tobytes())
 def test_distinct(self):self.assertEqual(len({a.tobytes() for a in self.images.values()}),16)
if __name__=='__main__':unittest.main()
