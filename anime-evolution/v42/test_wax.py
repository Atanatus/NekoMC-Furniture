import io,unittest,hashlib,zipfile
from PIL import Image
import build_v42 as q
class Wax(unittest.TestCase):
 def test_all_pairs(self):
  for n in q.S:self.assertTrue(q.check_pair(n))
 def test_canonical(self):
  a=q.canonical();self.assertEqual(len(a),51);self.assertEqual(len({hashlib.sha256(b).hexdigest() for b in a.values()}),51)
 def test_color_identity(self):
  for n in ('red','green','blue','orange','cyan','magenta','yellow','pink'):
   a=q.wax(n);p=a.getpixel((4,48));self.assertEqual(p[:3],q.rgb(q.S[n][0]))
 def test_glow_no_fake_flame(self):
  for n in q.S:
   off,on=q.wax(n),q.wax(n,True)
   self.assertEqual(off.getchannel('A').tobytes(),on.getchannel('A').tobytes());self.assertEqual(on.getchannel('A').getbbox(),(0,20,8,64));self.assertEqual(off.crop((0,43,8,64)).tobytes(),on.crop((0,43,8,64)).tobytes())
 def test_items_visible(self):
  for n in q.S:
   im=q.icon(n).resize((16,16),Image.Resampling.NEAREST);self.assertGreater(sum(a>0 for a in im.getchannel('A').tobytes()),48);self.assertGreaterEqual(im.getchannel('A').getbbox()[3],15)
 def test_native_rectangles(self):
  for n in q.S:
   a=q.wax(n).getchannel('A');self.assertEqual(sum(v>0 for v in a.tobytes()),336)
if __name__=='__main__':unittest.main(verbosity=2)
