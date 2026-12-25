import gzip, importlib.util, json, pathlib, struct, subprocess, sys, tempfile, unittest
p=pathlib.Path(__file__).with_name('Exportar-Circulacion-Sponge.py');s=importlib.util.spec_from_file_location('adapter',p);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
def string(s):b=s.encode();return struct.pack('>H',len(b))+b
def tag(t,k,v):return bytes([t])+string(k)+v
def i(n):return struct.pack('>i',n)
def short(n):return struct.pack('>h',n)
def comp(tags):return b''.join(tags)+b'\0'
def list_empty():return b'\x0a'+i(0)
def var(n):
 r=bytearray()
 while n>127:r.append((n&127)|128);n>>=7
 r.append(n);return r
PALETTE={'minecraft:air':0,'minecraft:stone':1,'minecraft:oak_door[facing=north,half=lower,hinge=left,open=true,powered=false]':2,'minecraft:water[level=0]':3,'minecraft:stone_slab[type=bottom,waterlogged=false]':4,'minecraft:light[level=14,waterlogged=false]':5,'custom:unknown':6}
def fixture(w=4,h=4,l=2,values=None,palette=None,version=2,extra=(),raw_data=None,pm=None):
 pal=PALETTE if palette is None else palette
 if values is None:values=[1]*(w*l)+[0]*(w*l*(h-1))
 data=raw_data if raw_data is not None else b''.join(bytes(var(n)) for n in values)
 fields=[tag(3,'Version',i(version)),tag(2,'Width',short(w)),tag(2,'Height',short(h)),tag(2,'Length',short(l)),tag(3,'PaletteMax',i(max(pal.values())+1 if pm is None else pm)),tag(10,'Palette',comp(tag(3,k,i(v)) for k,v in pal.items())),tag(7,'BlockData',i(len(data))+data),tag(11,'Offset',i(3)+i(0)+i(0)+i(0))]
 return tag(10,'Schematic',comp(fields+list(extra)))
def manifest(y=1,room=2):return {'version':1,'floors':[{'id':'synthetic','feet_y':y,'headroom':room}],'links':[],'routes':[{'id':'route','from':['synthetic',0,0],'to':['synthetic',2,0],'width':2,'allow':[],'doors':'open'}]}
class Tests(unittest.TestCase):
 def test_floor(self):
  grid,c=m.make_grid(m.load_schematic(gzip.compress(fixture())),manifest());self.assertEqual(grid['floors'][0]['grid'],['....','....']);self.assertEqual(c['.'],8)
 def test_stride(self):
  values=[1]*8+[0]*24;values[1+1*4+1*8]=1;grid,c=m.make_grid(m.load_schematic(fixture(values=values)),manifest());self.assertEqual(grid['floors'][0]['grid'],['....','.#..'])
 def test_unknown_dynamic_and_support(self):
  values=[1]*8+[0]*24;values[8:12]=[2,3,5,6];values[4]=4;values[5]=0;grid,c=m.make_grid(m.load_schematic(fixture(values=values)),manifest());self.assertEqual(grid['floors'][0]['grid'],['OOOO','O#..']);self.assertEqual(c['O'],5)
 def test_headroom(self):
  values=[1]*8+[0]*24;values[24]=1;schem=m.load_schematic(fixture(values=values));self.assertEqual(m.make_grid(schem,manifest(room=2))[0]['floors'][0]['grid'][0],'....');self.assertEqual(m.make_grid(schem,manifest(room=3))[0]['floors'][0]['grid'][0],'#...')
 def test_no_inferred_links(self):
  ma=manifest();ma['floors'].append({'id':'other','feet_y':2,'headroom':2});g,c=m.make_grid(m.load_schematic(fixture()),ma);self.assertEqual(g['links'],[]);self.assertEqual(g['floors'][1]['grid'],['####','####'])
 def test_varint_two_bytes(self):
  pal={'minecraft:air':0,'minecraft:stone':130};values=[130]*8+[0]*24;self.assertEqual(m.make_grid(m.load_schematic(fixture(values=values,palette=pal)),manifest())[1]['.'],8)
 def test_bad_palette(self):
  for raw in (fixture(palette={'minecraft:air':0,'minecraft:stone':0}),fixture(pm=100),fixture(raw_data=b'\x7f'*32)):
   self.assertRaises(ValueError,m.load_schematic,raw)
 def test_bad_varint(self):
  for data in (b'\x80',b'\x80\x00'+b'\0'*31,b'\x80'*6,b'\0'*33,b'\0'*31):self.assertRaises(ValueError,m.load_schematic,fixture(raw_data=data))
 def test_truncated(self):
  f=fixture();self.assertRaises(ValueError,m.load_schematic,f[:-2]);self.assertRaises(ValueError,m.load_schematic,f+b'\0');self.assertRaises(ValueError,m.load_schematic,gzip.compress(f)[:-4]);self.assertRaises(ValueError,m.load_schematic,gzip.compress(f)+gzip.compress(f))
 def test_version(self):self.assertRaises(ValueError,m.load_schematic,fixture(version=3))
 def test_entity_nonempty(self):
  for key in ('Entities','BlockEntities','TileEntities'):
   self.assertRaises(ValueError,m.load_schematic,fixture(extra=[tag(9,key,b'\x0a'+i(1)+b'\0')]))
 def test_empty_entities_allowed(self):self.assertEqual(m.make_grid(m.load_schematic(fixture(extra=[tag(9,'Entities',list_empty()),tag(9,'BlockEntities',list_empty())])),manifest())[1]['.'],8)
 def test_duplicate_nbt(self):self.assertRaises(ValueError,m.load_schematic,fixture(extra=[tag(3,'Version',i(2))]))
 def test_dims(self):self.assertRaises(ValueError,m.load_schematic,fixture(w=513,raw_data=b''));self.assertRaises(ValueError,m.load_schematic,fixture(h=0,raw_data=b''))
 def test_limits(self):
  old=m.MAX_NBT;m.MAX_NBT=100
  try:self.assertRaises(ValueError,m.get_nbt_bytes,gzip.compress(b'x'*1000))
  finally:m.MAX_NBT=old
  old=m.MAX_COMPRESSED;m.MAX_COMPRESSED=20
  try:self.assertRaises(ValueError,m.get_nbt_bytes,b'x'*21)
  finally:m.MAX_COMPRESSED=old
 def test_nbt_tag_depth(self):
  deep=b'\0'
  for _ in range(26):deep=tag(10,'nested',deep)+b'\0'
  self.assertRaises(ValueError,m.Reader(tag(10,'root',deep)).parse)
 def test_manifest(self):
  s=m.load_schematic(fixture())
  for ma in (manifest(y=0),manifest(room=1),manifest(y=3),manifest(room=10)):
   self.assertRaises(ValueError,m.make_grid,s,ma)
  ma=manifest();ma['floors'].append(dict(ma['floors'][0]));self.assertRaises(ValueError,m.make_grid,s,ma)
 def test_json_duplicate(self):self.assertRaises(ValueError,m.pairs,[('x',1),('x',2)])
if __name__=='__main__':
 if '--v29' in sys.argv:
  j=sys.argv.index('--v29');vp=pathlib.Path(sys.argv[j+1]);del sys.argv[j:j+2]
  class Integration(unittest.TestCase):
   def run_grid(self,values,width=2):
    with tempfile.TemporaryDirectory() as td:
     path=pathlib.Path(td)/'synthetic.json';ma=manifest();ma['routes'][0]['width']=width;grid,_=m.make_grid(m.load_schematic(fixture(values=values)),ma);path.write_text(json.dumps(grid),encoding='utf-8');proc=subprocess.run([sys.executable,'-B',str(vp),str(path),'--redacted'],capture_output=True,text=True,check=False);return proc.returncode,json.loads(proc.stdout)
   def test_v29_accepts_clear_grid(self):
    code,r=self.run_grid(None);self.assertEqual(code,0);self.assertEqual(r['passed'],1)
   def test_v29_rejects_unknown_door_barrier(self):
    values=[1]*8+[0]*24;values[1+8]=2;values[1+4+8]=2;code,r=self.run_grid(values,width=1);self.assertEqual(code,1);self.assertEqual(r['reason_counts'],{'NO_ROUTE':1})
 unittest.main(verbosity=2)
