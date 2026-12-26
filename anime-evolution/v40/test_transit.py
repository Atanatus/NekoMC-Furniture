import io,unittest
from PIL import Image
from build_v40 import FAMILIES,render,canonical,signatures,check_masks,P
class TransitTests(unittest.TestCase):
 def setUp(self):self.images={n:render(n) for n in FAMILIES}
 def test_materials(self):signatures(self.images)
 def test_swapped_power(self):
  self.images['powered_rail'],self.images['powered_rail_on']=self.images['powered_rail_on'],self.images['powered_rail']
  with self.assertRaises(AssertionError):signatures(self.images)
 def test_inactive_detector(self):
  self.images['detector_rail_on']=self.images['detector_rail'].copy()
  with self.assertRaises(AssertionError):signatures(self.images)
 def test_active_head_change(self):
  self.images['activator_rail_on'].putpixel((12,23),(255,0,0))
  with self.assertRaises(AssertionError):signatures(self.images)
 def test_bad_corner_join(self):
  self.images['rail_corner'].putpixel((12,63),(255,0,0))
  with self.assertRaises(AssertionError):signatures(self.images)
 def test_canonical(self):
  c=canonical();self.assertEqual(len(c),8)
  for n,a in self.images.items():
   im=Image.open(io.BytesIO(c[P+'textures/block/'+n+'.png']));self.assertEqual(im.mode,'RGB');self.assertEqual(im.tobytes(),a.tobytes())
 def test_masks(self):
  from PIL import ImageDraw
  masks={n:Image.new('L',(64,64),255) for n in FAMILIES}
  for n in FAMILIES:
   masks[n].putpixel((0,0),0);self.images[n].putalpha(masks[n])
  self.assertTrue(check_masks(self.images,masks))
  self.images['rail'].putpixel((0,0),(0,0,0,255))
  with self.assertRaises(AssertionError):check_masks(self.images,masks)
if __name__=='__main__':unittest.main()
