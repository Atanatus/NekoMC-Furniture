import unittest,zipfile,io
from pathlib import Path
from PIL import Image
import build_v44 as b
class Circuit(unittest.TestCase):
 def test_complete_16(self):self.assertEqual(len(b.images()),16)
 def test_oxidation_and_independent_signal(self):self.assertEqual(len(b.structural_checks()),4)
 def test_canonical(self):
  self.assertEqual(set(b.canonical()),set(b.images()))
  for k,v in b.canonical().items():self.assertEqual(Image.open(io.BytesIO(v)).convert('RGB').tobytes(),b.images()[k].tobytes())
 def test_all_opaque(self):
  for v in b.images().values():self.assertEqual(set(v.convert('RGBA').getchannel('A').tobytes()),{255})
 def test_16px_distinction(self):
  self.assertEqual(len({v.resize((16,16),Image.Resampling.NEAREST).tobytes() for v in b.images().values()}),16)
 def test_crystal_only_on_signal(self):
  for f in b.FAMILIES:
   for l in (False,True):self.assertNotEqual(b.bulb(f,l,False).getpixel((31,30)),b.bulb(f,l,True).getpixel((31,30)))
 def test_frame_stable(self):
  for f in b.FAMILIES:
   self.assertEqual(len({b.bulb(f,*st).crop((0,0,64,16)).tobytes() for st in b.STATES}),1)
if __name__=='__main__':unittest.main(verbosity=2)
