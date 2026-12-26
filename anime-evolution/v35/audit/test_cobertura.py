import importlib.util,io,json,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image
spec=importlib.util.spec_from_file_location('coverage',Path(__file__).with_name('Auditar-Cobertura-Arte.py'))
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
def png(col=(4,5,6,255),compress=1):
 b=io.BytesIO();Image.new('RGBA',(2,2),col).save(b,format='PNG',compress_level=compress);return b.getvalue()
def zfiles(f):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w') as z:
  for k,v in f.items():z.writestr(k,v)
 return zipfile.ZipFile(b)
class Test(unittest.TestCase):
 def test_equal_pixels(self):
  p,q=png(compress=1),png(compress=9)
  self.assertNotEqual(p,q);self.assertEqual(a.pixel_class(p,q),'present_identical_rgba_different_bytes')
 def test_equal_bytes(self):self.assertEqual(a.pixel_class(png(),png()),'present_unchanged_bytes')
 def test_absent(self):self.assertEqual(a.pixel_class(png(),None),'absent_fallback')
 def test_changed(self):self.assertEqual(a.pixel_class(png(),png((45,5,6,255))),'present_modified_rgba')
 def test_native_scope(self):
  self.assertTrue(a.native_png(a.PREFIX+'item/tool.png'))
  self.assertFalse(a.native_png('assets/nekomc/textures/item/tool.png'))
  self.assertFalse(a.native_png(a.PREFIX+'item/tool.png.mcmeta'))
  self.assertEqual(a.family(a.PREFIX+'entity/equipment/helmet.png'),'entity/equipment')
 def test_duplicate_zip(self):
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w') as z:
   import warnings
   with warnings.catch_warnings():
    warnings.simplefilter('ignore');z.writestr('x','a');z.writestr('x','b')
  with zipfile.ZipFile(b) as z:
   with self.assertRaises(ValueError):a.unique_names(z)
 def test_aggregate_dedup_and_alternative_provenance(self):
  one=a.PREFIX+'item/one.png';two=a.PREFIX+'block/two.png';three=a.PREFIX+'entity/mob/three.png';four=a.PREFIX+'gui/four.png'
  with zfiles({n:png() for n in (one,two,three,four)}) as native,zfiles({n:png((10,20,30,255)) for n in (one,two,three)}|{'assets/nekomc/textures/item/one.png':png()}) as pack:
   with patch.object(a,'evidence',return_value=({one:[(8,'directed_art'),(21,'orientation_finish')]},{})),patch.object(a,'creature_scope',return_value={three}):
    r=a.audit(native,pack,Path('.'))
   self.assertEqual(r['totals']['inventory'],4);self.assertEqual(r['totals']['directed_art'],1)
   self.assertEqual(r['totals']['v07_general_pipeline_no_later_proof'],1);self.assertEqual(r['totals']['v07_creature_uv_pipeline'],1);self.assertEqual(r['totals']['absent_fallback'],1)
   self.assertEqual(r['native_path_evidence_overlap'],1)
 def test_priority_reject_shared_and_tinted(self):
  files={}
  for n in ['lead','saddle','bucket']:
   files[a.PREFIX+f'item/{n}.png']=png()
   files[f'assets/minecraft/models/item/{n}.json']=json.dumps({'parent':'item/generated','textures':{'layer0':'item/'+('shared' if n=='saddle' else n)}})
   files[f'assets/minecraft/items/{n}.json']=json.dumps({'model':{'type':'minecraft:model','model':'item/'+n,**({'tints':[{}]} if n=='bucket' else {})}})
  with zfiles(files) as z:
   self.assertEqual(a.priority_candidates(z,set(files),{})['urban_accessories'],['lead'])
   self.assertEqual(a.priority_candidates(z,set(files),{a.PREFIX+'item/lead.png'})['urban_accessories'],[])
 def test_v35_overlay_exact_path(self):
  with tempfile.TemporaryDirectory() as d:
   src=Path(d);(src/'v35').mkdir()
   one=a.PREFIX+'item/bucket.png';two=a.PREFIX+'item/lead.png';three=a.PREFIX+'item/unknown.png'
   alias='assets/nekomc/textures/item/bucket.png'
   with zipfile.ZipFile(src/'v35/CEL-EVERYDAY-v35-Original-Icons.zip','w') as z:
    for n in (one,two,three,alias):z.writestr(n,png(compress=1))
   with zfiles({one:png(compress=9),two:png((33,11,12,255)),three:png(),alias:png()}) as pack:
    good,metrics=a.overlay_stage(src,35,pack,{one,two})
   self.assertEqual(good,{one})
   self.assertEqual(metrics,{'overlay_targets':3,'overlay_byte_matches':0,'overlay_pixel_matches':1,'overlay_unverified':2})
 def test_v35_missing_overlay(self):
  with tempfile.TemporaryDirectory() as d:
   with zfiles({}) as pack:
    with self.assertRaisesRegex(ValueError,'missing v35'):a.overlay_stage(Path(d),35,pack,set())
 def test_version_gate(self):
  with zfiles({}) as native,zfiles({}) as pack:
   with self.assertRaisesRegex(ValueError,'unsupported'):a.audit(native,pack,Path('.'),36)
if __name__=='__main__':unittest.main()
