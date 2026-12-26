"""Offline regression: directional meaning, static silhouette, and canonical frame identity."""
import unittest,hashlib,io
from pathlib import Path
from PIL import Image,ImageOps
import build_v38 as b
class NavigatorTests(unittest.TestCase):
 def test_all_states_are_unique(self):
  r=b.renders();self.assertEqual(len(r),64);self.assertEqual(len({hashlib.sha256(v.tobytes()).digest() for v in r.values()}),64)
 def test_static_binary_contiguous_silhouettes(self):
  for t in b.FAMILIES:
   rows=[b.frame(t,i) for i in range(32)]
   self.assertEqual(len({row.getchannel('A').tobytes() for row in rows}),1)
   for row in rows:
    self.assertTrue(b.connected_alpha(row));self.assertEqual(row.getbbox(),b.BOUNDS[t])
 def test_high_resolution_orientation(self):
  for t in b.FAMILIES:
   for i in range(32):
    err,count=b.original_angle(b.frame(t,i),t,i,64);self.assertLessEqual(err,11.25);self.assertGreaterEqual(count,45)
 def test_inventory_orientation(self):
  for t in b.FAMILIES:
   for i in range(32):
    err,count=b.original_angle(b.frame(t,i),t,i,16);self.assertLessEqual(err,25);self.assertGreaterEqual(count,3)
 def test_opposite_phase_fails(self):
  for t in b.FAMILIES:
   for i in range(32):
    err,_=b.original_angle(b.frame(t,(i+16)%32),t,i,64);self.assertGreater(err,150)
 def test_mirrored_east_west_fails(self):
  for t in b.FAMILIES:
   for i in (8,24):
    err,_=b.original_angle(ImageOps.mirror(b.frame(t,i)),t,i,64);self.assertGreater(err,150)
 def test_disconnected_and_translucent_alpha_fail(self):
  a=b.frame('compass',0);a.putpixel((0,0),(255,255,255,255));self.assertFalse(b.connected_alpha(a));a=b.frame('compass',0);a.putpixel((30,20),(255,255,255,100));self.assertFalse(b.connected_alpha(a))
 def test_canonical_overlay_matches_every_frame(self):
  data=b.canonical();self.assertEqual(len(data),64)
  for k,i in b.renders().items():self.assertEqual(Image.open(io.BytesIO(data[k])).convert('RGBA').tobytes(),i.tobytes())
 def test_nested_selector_ids(self):
  nested={'type':'minecraft:condition','on_true':{'type':'minecraft:range_dispatch','entries':[{'model':{'type':'minecraft:model','model':'minecraft:item/compass_00'}}]},'on_false':{'type':'minecraft:model','model':'minecraft:item/compass_16'}}
  self.assertEqual(b.model_ids(nested),{'minecraft:item/compass_00','minecraft:item/compass_16'})
if __name__=='__main__':unittest.main()
