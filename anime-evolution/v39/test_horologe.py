import unittest,io
from PIL import Image,ImageOps
from build_v39 import frame,phase_check,canonical,PREFIX
class TestClock(unittest.TestCase):
 def setUp(self):self.frames=[frame(i) for i in range(64)]
 def test_phase(self):self.assertEqual(len(phase_check(self.frames)),256)
 def test_mirrored(self):
  with self.assertRaises(AssertionError):phase_check([ImageOps.mirror(i) for i in self.frames])
 def test_inverted(self):
  with self.assertRaises(AssertionError):phase_check(self.frames[32:]+self.frames[:32])
 def test_stationary(self):
  with self.assertRaises(AssertionError):phase_check([self.frames[0]]*64)
 def test_missing_disc(self):
  ims=[im.copy() for im in self.frames]
  for y in range(64):
   for x in range(64):
    if ims[0].getpixel((x,y))==(255,218,122,255):ims[0].putpixel((x,y),(89,166,206,255))
  with self.assertRaises(AssertionError):phase_check(ims)
 def test_canonical(self):
  c=canonical();self.assertEqual(len(c),64)
  for i,im in enumerate(self.frames):self.assertEqual(im.tobytes(),Image.open(io.BytesIO(c[PREFIX+f'{i:02}.png'])).convert('RGBA').tobytes())
 def test_alpha(self):
  a=self.frames[0].getchannel('A')
  self.assertEqual(a.getbbox(),(4,0,60,64))
  self.assertEqual(set(a.tobytes()),{0,255})
  for im in self.frames:self.assertEqual(im.getchannel('A').tobytes(),a.tobytes())
if __name__=='__main__':unittest.main()
