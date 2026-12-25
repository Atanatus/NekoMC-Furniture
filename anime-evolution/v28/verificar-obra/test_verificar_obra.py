import importlib.util, pathlib, sys, tempfile, unittest
p=pathlib.Path(__file__).with_name('Verificar-Obra.py')
spec=importlib.util.spec_from_file_location('verificar_obra',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
class TestValidator(unittest.TestCase):
 def setUp(self):
  self.cat={'seat':m.Spec('floor',(0,0,0),(16,16,16)),'table':m.Spec('floor',(0,0,0),(32,16,16)),'roof':m.Spec('ceiling',(0,0,0),(16,32,16)),'wall':m.Spec('wall',(0,0,0),(16,16,16)),'big':m.Spec('floor',(0,0,0),(16,16,16*129))};
  for id in ['puerta_corredera_5x4','seg_puerta_5x4','lavabo_puerta_hombres','seg_ordenador','trampilla_metal_inox','puerto_coupe','transporte_avion_azur','urban_bolardo_retractil','vial_semaforo_test','metro_utileria_test','boveda_moderna','puerto_faro_esfera']:self.cat[id]=self.cat['seat']
  self.h='H\tfixture\t-4\t0\t-4\t8\t12\t8'
 def check(self,*rows,header=None):return m.validate('\n'.join([header or self.h,*rows]),self.cat)
 def codes(self,*rows,header=None):return {e['code'] for e in self.check(*rows,header=header)['issues']}
 def test_valid(self):self.assertEqual(self.check('F\tseat\t0\t1\t0\t0','B\t0\t0\t0\tminecraft:air\tminecraft:stone')['status'],'PASS_STATIC_ONLY')
 def test_all_exclusions(self):
  for id in self.cat:
   if id not in ('seat','table','roof','big'):
    with self.subTest(id=id):self.assertIn('ADAPTER_REJECT',self.codes(f'F\t{id}\t0\t1\t0\t0'))
 def test_unknown(self):self.assertIn('UNKNOWN_ID',self.codes('F\tunknown\t0\t1\t0\t0'))
 def test_rotated(self):
  for r,q in enumerate(((1,1,0),(0,1,1),(-1,1,0),(0,1,-1))):
   with self.subTest(r=r):self.assertEqual(set(m.footprint(self.cat['table'],(0,1,0),r)),{(0,1,0),q})
 def test_overlap(self):self.assertIn('FOOTPRINT_OVERLAP',self.codes('F\ttable\t0\t1\t0\t0','F\tseat\t1\t1\t0\t0'))
 def test_outside_footprint(self):self.assertIn('FOOTPRINT_OUTSIDE',self.codes('F\ttable\t8\t1\t0\t0'))
 def test_big(self):self.assertIn('FOOTPRINT',self.codes('F\tbig\t0\t1\t0\t0'))
 def test_block_air_allows_furniture(self):self.assertEqual(self.check('F\tseat\t0\t1\t0\t0','B\t0\t1\t0\tminecraft:stone\tminecraft:air')['status'],'PASS_STATIC_ONLY')
 def test_block_conflict(self):self.assertIn('NEW_FURNITURE_CONFLICT',self.codes('F\tseat\t0\t1\t0\t0','B\t0\t1\t0\tminecraft:air\tminecraft:stone'))
 def test_support(self):
  self.assertIn('NEW_SUPPORT_REMOVED',self.codes('F\tseat\t0\t1\t0\t0','B\t0\t0\t0\tminecraft:stone\tminecraft:air'))
  self.assertIn('NEW_SUPPORT_REMOVED',self.codes('F\troof\t0\t1\t0\t0','B\t0\t3\t0\tminecraft:stone\tminecraft:cave_air'))
 def test_row(self):
  for r in ('F\tseat\t0\t1\t0\t4','F\tseat\t0\t1\t0\t-1','F\tseat\t99\t1\t0\t0','F\t../x\t0\t1\t0\t0','B\t0\t0\t0\tbad\tminecraft:stone','B\t0\t0\t0\tminecraft:stone[x]\tminecraft:air','B\t0\t0\t0\tminecraft:stone[x=a,x=b]\tminecraft:air','B\t2147483648\t0\t0\tminecraft:air\tminecraft:stone'):
   with self.subTest(row=r):self.assertIn('ROW',self.codes(r))
 def test_duplicate(self):
  r='F\tseat\t0\t1\t0\t0';self.assertIn('ROW',self.codes(r,r));r='B\t0\t0\t0\tminecraft:air\tminecraft:stone';self.assertIn('ROW',self.codes(r,r))
 def test_chunk_cap(self):
  self.assertEqual(m.chunk_count(((-1,0,-1),(0,0,0))),4);self.assertIn('CHUNK_CAP',self.codes(header='H\tfixture\t0\t0\t0\t79\t12\t79'))
  self.assertNotIn('CHUNK_CAP',self.codes(header='H\tfixture\t0\t0\t0\t95\t12\t63'))
 def test_piece_cap(self):self.assertIn('PIECE_CAP',self.codes(*['F\tseat\t0\t1\t0\t0']*181))
 def test_block_cap(self):self.assertIn('BLOCK_CAP',self.codes(*['B\t0\t0\t0\tminecraft:air\tminecraft:stone']*18001))
 def test_sha_reject(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'fake.jar';p.write_bytes(b'wrong')
   with self.assertRaises(ValueError):m.specs_from_jar(p)
 def test_header(self):
  for h in ('H\tfixture\t2\t0\t0\t1\t1\t1','H\tfixture\t0\t-65\t0\t1\t1\t1','H\tfixture\t0\t0\t0\t257\t1\t1','H\t../fixture\t0\t0\t0\t1\t1\t1'):
   with self.subTest(header=h):self.assertIn('HEADER',self.codes(header=h))
if __name__=='__main__':unittest.main(verbosity=2)
