import importlib.util, pathlib, sys, unittest, copy
p=pathlib.Path(__file__).with_name('Verificar-Circulacion.py');s=importlib.util.spec_from_file_location('circulacion',p);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
def route(a,b,**kw):return {'id':'route','from':a,'to':b,'width':1,'allow':[],'doors':'open',**kw}
def plan(grid,r,links=None,other=None):return {'version':1,'floors':[{'id':'ground','grid':grid}]+(other or []),'links':links or [],'routes':[r]}
def link(a,b,**kw):return {'from':a,'to':b,'mode':'stairs','direction':'both','width':1,**kw}
class Tests(unittest.TestCase):
 def test_connected(self):
  r=m.audit(plan(['.....'],route(['ground',0,0],['ground',4,0])));self.assertEqual(r['status'],'PASS_SCHEMATIC_ONLY');self.assertEqual(r['routes'][0]['steps'],4)
 def test_disconnected(self):self.assertEqual(m.audit(plan(['..#..'],route(['ground',0,0],['ground',4,0])))['reason_counts'],{'NO_ROUTE':1})
 def test_no_diagonal(self):self.assertEqual(m.audit(plan(['.#','#.'],route(['ground',0,0],['ground',1,1])))['failed'],1)
 def test_open_door(self):self.assertEqual(m.audit(plan(['..D..'],route(['ground',0,0],['ground',4,0])))['passed'],1)
 def test_closed_door(self):self.assertEqual(m.audit(plan(['..D..'],route(['ground',0,0],['ground',4,0],doors='closed')))['failed'],1)
 def test_locked_door(self):self.assertEqual(m.audit(plan(['..O..'],route(['ground',0,0],['ground',4,0])))['failed'],1)
 def test_width_narrow(self):
  g=['.....','..#..'];a=['ground',0,0];b=['ground',3,0];self.assertEqual(m.audit(plan(g,route(a,b)))['passed'],1);self.assertEqual(m.audit(plan(g,route(a,b,width=2)))['reason_counts'],{'NO_ROUTE':1})
 def test_width_two(self):self.assertEqual(m.audit(plan(['..DD..','..DD..'],route(['ground',0,0],['ground',4,0],width=2)))['passed'],1)
 def test_endpoint_clearance(self):self.assertEqual(m.audit(plan(['....'],route(['ground',0,0],['ground',2,0],width=2)))['reason_counts'],{'START_CLEARANCE':1})
 def test_vertical_explicit(self):
  other=[{'id':'upper','grid':['...']}];a=['ground',0,0];b=['upper',2,0];l=link(['ground',1,0],['upper',1,0]);self.assertEqual(m.audit(plan(['...'],route(a,b,allow=['stairs']),other=other))['failed'],1);self.assertEqual(m.audit(plan(['...'],route(a,b,allow=['stairs']),links=[l],other=other))['passed'],1)
 def test_mode(self):
  other=[{'id':'upper','grid':['...']}];a=['ground',0,0];b=['upper',2,0];l=link(['ground',1,0],['upper',1,0],mode='lift');self.assertEqual(m.audit(plan(['...'],route(a,b,allow=['stairs']),links=[l],other=other))['failed'],1);self.assertEqual(m.audit(plan(['...'],route(a,b,allow=['lift']),links=[l],other=other))['passed'],1)
 def test_directed(self):
  other=[{'id':'upper','grid':['...']}];a=['ground',0,0];b=['upper',2,0];l=link(['ground',1,0],['upper',1,0],mode='escalator',direction='forward');self.assertEqual(m.audit(plan(['...'],route(a,b,allow=['escalator']),links=[l],other=other))['passed'],1);self.assertEqual(m.audit(plan(['...'],route(b,a,allow=['escalator']),links=[l],other=other))['failed'],1)
 def test_link_width(self):
  other=[{'id':'upper','grid':['....','....']}];a=['ground',0,0];b=['upper',2,0];l=link(['ground',1,0],['upper',1,0]);self.assertEqual(m.audit(plan(['....','....'],route(a,b,width=2,allow=['stairs']),links=[l],other=other))['failed'],1);l['width']=2;self.assertEqual(m.audit(plan(['....','....'],route(a,b,width=2,allow=['stairs']),links=[l],other=other))['passed'],1)
 def test_invalid_link(self):
  other=[{'id':'upper','grid':['.#.']}];l=link(['ground',1,0],['upper',1,0]);r=m.audit(plan(['...'],route(['ground',0,0],['ground',2,0]),links=[l],other=other));self.assertEqual(r['blocked_links'],2);self.assertEqual(r['status'],'FAIL_SCHEMATIC')
 def test_duplicate_link(self):
  other=[{'id':'upper','grid':['...']}];l=link(['ground',1,0],['upper',1,0]);self.assertRaises(ValueError,m.audit,plan(['...'],route(['ground',0,0],['ground',2,0]),links=[l,l],other=other))
 def test_bad_grid(self):
  for g in (['..','.'],['?'],[],['..','']):self.assertRaises(ValueError,m.audit,plan(g,route(['ground',0,0],['ground',0,0])))
 def test_bad_point(self):self.assertRaises(ValueError,m.audit,plan(['..'],route(['ground',True,0],['ground',1,0])))
 def test_redact(self):
  r=m.audit(plan(['...'],route(['ground',0,0],['ground',2,0])),True);self.assertNotIn('routes',r);self.assertNotIn('blocked_directed_link_indexes',r);self.assertNotIn('ground',str(r))
 def test_json_duplicate(self):self.assertRaises(ValueError,m.no_duplicate_pairs,[('k',1),('k',2)])
if __name__=='__main__':unittest.main(verbosity=2)
