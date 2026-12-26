import importlib.util,io,unittest,zipfile,tempfile,subprocess,sys,hashlib,json
from pathlib import Path
from PIL import Image
PATH=Path(__file__).with_name('Auditar-Alfa-Bloques.py');spec=importlib.util.spec_from_file_location('alpha_tool',PATH);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def png(size,alpha=255,corner=False):
 im=Image.new('RGBA',size,(10,20,30,alpha));
 if corner:im.putpixel((0,0),(0,0,0,0))
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
class Test(unittest.TestCase):
 def test_opaque_exact(self):self.assertFalse(m.alpha_compare(png((2,2)),png((4,4)))['opaque_to_transparent'])
 def test_opaque_hole(self):self.assertTrue(m.alpha_compare(png((2,2)),png((4,4),corner=True))['opaque_to_transparent'])
 def test_aspect(self):self.assertTrue(m.alpha_compare(png((2,2)),png((4,8)))['aspect_ratio_changed'])
 def test_expected_cutout(self):self.assertFalse(m.alpha_compare(png((2,2),corner=True),png((2,2),corner=True))['opaque_to_transparent']);self.assertTrue(m.alpha_compare(png((2,2),corner=True),png((2,2),corner=True))['alpha_exact_nearest'])
 def test_alpha_drift(self):self.assertFalse(m.alpha_compare(png((2,2),corner=True),png((4,4),corner=True))['alpha_exact_nearest'])
 def test_cli_and_missing(self):
  with tempfile.TemporaryDirectory() as td:
   n=Path(td)/'n.zip';p=Path(td)/'p.zip';k=m.PREFIX+'x.png'
   with zipfile.ZipFile(n,'w') as z:z.writestr(k,png((2,2)))
   with zipfile.ZipFile(p,'w') as z:z.writestr('metadata','x')
   hn=m.digest(n,'sha1');hp=m.digest(p,'sha256');cmd=[sys.executable,'-B',str(PATH),'--client',str(n),'--pack',str(p),'--expected-client-sha1',hn,'--expected-pack-sha256',hp]
   r=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(r.returncode,1);self.assertEqual(json.loads(r.stdout)['counts']['missing'],1);self.assertEqual(m.digest(n,'sha1'),hn);self.assertEqual(m.digest(p,'sha256'),hp)
   r=subprocess.run(cmd[:-1]+['0'*64],capture_output=True,text=True);self.assertEqual(r.returncode,2)
if __name__=='__main__':unittest.main()
