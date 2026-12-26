import importlib.util,pathlib,sys,unittest
p=pathlib.Path(__file__).with_name('Convertir-Asientos.py');s=importlib.util.spec_from_file_location('seats',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def seat(x,y,z,f='north',sector='a'):return dict(x=str(x),y=str(y),z=str(z),facing=f,tier='1',sector=sector,blockdata='minecraft:polished_blackstone_brick_stairs[facing='+f+',half=bottom,shape=straight,waterlogged=false]')
def gate(s='a',x=0):return dict(sector=s,id='entry',x=str(x),y='62',z='1')
class Test(unittest.TestCase):
 def test_gap(self):self.assertEqual(m.convert('fixture',[seat(x,63,0) for x in (0,1,2,4,5)],[gate()]).count('\nR\t'),2)
 def test_axis(self):self.assertIn('\t0\t1\teast\t',m.convert('fixture',[seat(1,63,z,'east') for z in range(3)],[gate()]))
 def test_map(self):s=seat(0,63,0);s.pop('sector');self.assertIn('R\ta\t',m.convert('fixture',[s],[gate()],{('1','north'):'a'}))
 def test_duplicate(self):self.assertRaises(ValueError,m.convert,'fixture',[seat(0,63,0)]*2,[gate()])
 def test_bad_state(self):s=seat(0,63,0);s['blockdata']=s['blockdata'].replace('straight','inner_left');self.assertRaises(ValueError,m.convert,'fixture',[s],[gate()])
 def test_gate_unknown(self):self.assertRaises(ValueError,m.convert,'fixture',[seat(0,63,0)],[gate('b')])
 def test_split(self):self.assertEqual(m.convert('fixture',[seat(x,63,0) for x in range(600)],[gate()]).count('\nR\t'),3)
if __name__=='__main__':unittest.main(verbosity=2)
