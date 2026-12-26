import io,unittest,zipfile,tempfile,hashlib
from pathlib import Path
from PIL import Image
import build_v43 as v
class Aura(unittest.TestCase):
 def test_canonical(self):
  a=v.canonical();self.assertEqual(len(a),11)
  for k,raw in a.items():self.assertEqual(Image.open(io.BytesIO(raw)).convert('RGB').tobytes(),v.images()[k].tobytes())
 def test_states(self):
  off,on=v.lamp(False),v.lamp(True)
  self.assertEqual(off.crop((0,0,64,8)).tobytes(),on.crop((0,0,64,8)).tobytes())
  self.assertNotEqual(off.crop((10,10,54,54)).tobytes(),on.crop((10,10,54,54)).tobytes())
 def test_sea_animation(self):
  im=v.images()[v.P+'textures/block/sea_lantern.png'];self.assertEqual(im.size,(64,320))
  frames=[im.crop((0,i*64,64,(i+1)*64)) for i in range(5)]
  self.assertEqual(len({f.tobytes() for f in frames}),5)
  self.assertEqual(len({f.crop((0,0,8,64)).tobytes() for f in frames}),1)
 def test_froglight_orientation(self):
  for c in v.COLORS:self.assertNotEqual(v.frog(c,False).tobytes(),v.frog(c,True).tobytes())
 def test_opaque_small_coverage(self):
  for k,im in v.images().items():
   self.assertEqual(im.convert('RGBA').getchannel('A').getextrema(),(255,255));self.assertGreaterEqual(len(set(im.resize((16,im.height//4),Image.Resampling.NEAREST).getdata())),6)
 def test_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'exist.zip';p.write_bytes(b'protected')
   with self.assertRaises(AssertionError):v.apply(p,p,p)
   self.assertEqual(p.read_bytes(),b'protected')
 def test_structural(self):self.assertTrue(v.structural_checks())
if __name__=='__main__':unittest.main(verbosity=2)
