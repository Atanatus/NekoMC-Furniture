from pathlib import Path
import json
import unittest
class BallAssets(unittest.TestCase):
 def test_overlay(self):
  root=Path(__file__).parent/'pack-ball-overlay'/'assets'/'nekomc'
  model=json.loads((root/'models/item/stadium_ball.json').read_bytes())
  item=json.loads((root/'items/stadium/ball.json').read_bytes())
  self.assertEqual(item['model']['model'],'nekomc:item/stadium_ball')
  self.assertEqual(len(model['elements']),21)
  self.assertEqual(set(model['textures']),{'panel','seam','shade','particle'})
  self.assertEqual(len([p for p in root.rglob('*') if p.is_file()]),8)
  for key in ('panel','seam','shade'):
   name='ball_'+key+'.png'
   self.assertEqual(model['textures'][key],'nekomc:block/stadium/ball_'+key)
   a=(root/'textures/stadium'/name).read_bytes()
   b=(root/'textures/block/stadium'/name).read_bytes()
   self.assertTrue(a.startswith(b'\x89PNG\r\n\x1a\n'))
   self.assertEqual(a,b)
  self.assertEqual(model['textures']['particle'],model['textures']['panel'])
if __name__=='__main__':unittest.main()
