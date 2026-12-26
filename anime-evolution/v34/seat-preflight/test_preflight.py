"""Synthetic tests only. No user map, coordinates, or server."""
import gzip,hashlib,importlib.util,json,struct,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).parent
SCRIPT=HERE/'Verificar-Asientos-Sponge.py'
spec=importlib.util.spec_from_file_location('preflight',SCRIPT);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
BASE='minecraft:polished_blackstone_brick_stairs'
STATE=BASE+'[facing=north,half=bottom,shape=straight,waterlogged=false]'
AIR='minecraft:air';STONE='minecraft:smooth_stone'

def tag(t,k,b):
    n=k.encode();return bytes([t])+struct.pack('>H',len(n))+n+b
def num(k,n):return tag(3,k,struct.pack('>i',n))
def small(k,n):return tag(2,k,struct.pack('>h',n))
def comp(k,b):return tag(10,k,b+b'\0')
def ints(k,v):return tag(11,k,struct.pack('>i',len(v))+b''.join(struct.pack('>i',i) for i in v))
def varint(n):
    out=bytearray()
    while n>=128:out.append((n&127)|128);n>>=7
    out.append(n);return bytes(out)
def schem(w,h,l,blocks,*,offset=(900,900,900),compressed=True,version=2,data_version=5136,raw_data=None,extra=b''):
    states=list(dict.fromkeys([AIR]+list(blocks.values())));p={s:i for i,s in enumerate(states)}
    data=b''.join(varint(p[blocks.get((x,y,z),AIR)]) for y in range(h) for z in range(l) for x in range(w)) if raw_data is None else raw_data
    body=num('Version',version)+num('DataVersion',data_version)+small('Width',w)+small('Height',h)+small('Length',l)+ints('Offset',offset)+num('PaletteMax',len(p))+comp('Palette',b''.join(num(s,i) for s,i in p.items()))+tag(7,'BlockData',struct.pack('>i',len(data))+data)+tag(9,'BlockEntities',b'\x0a'+struct.pack('>i',0))+extra
    b=comp('Schematic',body);return gzip.compress(b,mtime=0) if compressed else b

def plan_line(x=1,y=4,z=2,count=2,dx=1,dz=0,f='north',carrier=BASE,sector='a'):
    return '\t'.join(map(str,('R',sector,x,y,z,count,dx,dz,f,carrier)))
def gate_line(x=3,y=4,z=2,sector='a',id='g'):
    return '\t'.join(map(str,('G',sector,id,x,y,z)))
def plan(rows=None,gates=None,world='synthetic'):
    return ('\n'.join(['H\t'+world]+(rows if rows is not None else [plan_line()])+(gates if gates is not None else [gate_line()]))+'\n').encode()

class CLI(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.pp=self.root/'seat.tsv';self.sp=self.root/'tile.schem'
    def tearDown(self):self.tmp.cleanup()
    def run_cli(self,p=None,s=None,origin=(0,3,0),more=(),flags=()):
        self.pp.write_bytes(p if p is not None else plan());self.sp.write_bytes(s if s is not None else schem(6,5,4,{(1,1,2):STATE,(2,1,2):STATE,(3,0,2):STONE}))
        before=[hashlib.sha256(q.read_bytes()).digest() for q in (self.pp,self.sp)]
        cmd=[sys.executable,'-B',str(SCRIPT),'--plan',str(self.pp),'--schematic',str(self.sp),'--origin',*map(str,origin),*more,*flags]
        cp=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
        self.assertEqual(before,[hashlib.sha256(q.read_bytes()).digest() for q in (self.pp,self.sp)])
        out=json.loads(cp.stdout if cp.returncode in (0,1) else cp.stderr)
        return cp.returncode,out
    def test_exact_and_origin_not_offset(self):
        code,r=self.run_cli(flags=['--check-gates','--check-seat-clearance']);self.assertEqual(code,0);self.assertEqual(r['seats'],2);self.assertFalse(r['certifies_capacity']);self.assertTrue(r['runtime_review_required'])
    def test_reordered_properties(self):
        reordered=BASE+'[waterlogged=false,shape=straight,half=bottom,facing=north]'
        self.assertEqual(self.run_cli(s=schem(6,5,4,{(1,1,2):reordered,(2,1,2):STATE}))[0],0)
    def test_eight_outer_corners(self):
        rows=[plan_line(x=1,y=4,z=2,count=8)]
        blocks={(i+1,1,2):STATE.replace('straight','outer_left' if i%2 else 'outer_right') for i in range(8)}
        code,r=self.run_cli(p=plan(rows,[gate_line(x=10)]),s=schem(12,5,4,blocks),flags=['--details']);self.assertEqual(code,1);self.assertEqual(r['seat_mismatches'],8);self.assertEqual(r['seat_reasons'],{'shape':8});self.assertEqual(len(r['examples']),8)
    def test_inner_corner(self):
        code,r=self.run_cli(s=schem(6,5,4,{(1,1,2):STATE.replace('straight','inner_left'),(2,1,2):STATE}));self.assertEqual(code,1);self.assertEqual(r['seat_reasons'],{'shape':1})
    def test_wrong_facing_waterlogged_half_and_carrier(self):
        state=STATE.replace('north','south').replace('bottom','top').replace('false','true')
        code,r=self.run_cli(s=schem(6,5,4,{(1,1,2):state,(2,1,2):STATE.replace(BASE,'minecraft:red_nether_brick_stairs')}));self.assertEqual(code,1);self.assertEqual(r['seat_reasons'],{'carrier':1,'facing':1,'half':1,'waterlogged':1})
    def test_missing_defaults_fail_closed(self):
        code,r=self.run_cli(s=schem(6,5,4,{(1,1,2):BASE,(2,1,2):BASE+'[facing=north]'}));self.assertEqual(code,1);self.assertEqual(r['seat_reasons'],{'missing_facing':1,'missing_half':2,'missing_shape':2,'missing_waterlogged':2})
    def test_unknown_extra_property(self):
        code,r=self.run_cli(s=schem(6,5,4,{(1,1,2):STATE[:-1]+',custom=yes]',(2,1,2):STATE}));self.assertEqual(code,1);self.assertEqual(r['seat_reasons'],{'unexpected_property':1})
    def test_duplicate_property_rejected(self):
        code,r=self.run_cli(s=schem(6,5,4,{(1,1,2):STATE[:-1]+',shape=straight]',(2,1,2):STATE}));self.assertEqual(code,2);self.assertEqual(r['status'],'REJECTED')
    def test_wrong_origin_no_offset_inference(self):
        code,r=self.run_cli(origin=(50,3,0));self.assertEqual(code,1);self.assertEqual(r['seat_reasons'],{'outside_schematic':2});self.assertEqual(r['gate_reasons'],{'outside_schematic':1})
    def test_yzx_order_and_negative_world(self):
        # origin deliberately not zero; non-square dimensions expose axis errors.
        p=plan([plan_line(x=-8,y=11,z=-6,count=2)], [gate_line(x=-6,y=11,z=-6)])
        s=schem(8,5,3,{(2,1,1):STATE,(3,1,1):STATE,(4,0,1):STONE},offset=(123,456,789))
        self.assertEqual(self.run_cli(p=p,s=s,origin=(-10,10,-7),flags=['--check-gates'])[0],0)
    def test_reverse_row_direction_and_east(self):
        p=plan([plan_line(x=2,y=4,z=2,count=2,dx=0,dz=-1,f='east')],[gate_line(x=3,y=4,z=2)])
        s=schem(6,5,4,{(2,1,2):STATE.replace('north','east'),(2,1,1):STATE.replace('north','east')})
        self.assertEqual(self.run_cli(p=p,s=s)[0],0)
    def test_world_boundary_overflow(self):
        self.assertEqual(self.run_cli(p=plan([plan_line(x=m.WORLD_LIMIT,count=2)], [gate_line()]))[0],2)
        self.assertEqual(self.run_cli(origin=(m.WORLD_LIMIT,3,0))[0],2)
    def test_standard_height_runtime_headroom(self):
        p=plan([plan_line(y=318)], [gate_line(y=318)])
        s=schem(6,2,4,{(1,1,2):STATE,(2,1,2):STATE})
        code,r=self.run_cli(p=p,s=s,origin=(0,317,0));self.assertEqual(code,1);self.assertEqual(r['seat_reasons'],{'world_height_headroom':2})
    def test_plan_rejections(self):
        cases=[plan([plan_line(),plan_line()]),plan(gates=[gate_line(x=1)]),plan(gates=[gate_line(),gate_line()]),plan(gates=[gate_line(sector='b')]),plan([plan_line(dx=0,dz=1)]),plan([plan_line(count=0)]),plan([plan_line(count=257)]),plan([plan_line(dx=2,dz=0)]),plan([plan_line(carrier='minecraft:stone')]),plan([plan_line(f='up')]),plan([plan_line(x=2147483648)]),plan([plan_line(x=3)],[]),b'\xef\xbb\xbf'+plan(),b'H\tsynthetic\nH\tother\n'+plan(),b'R\tbad\n'+plan(),plan()+b'G\ta\tg2\t3\t4\t2\textra\n']
        for p in cases:
            with self.subTest(p=p[:70]):self.assertEqual(self.run_cli(p=p)[0],2)
    def test_comments_crlf(self):
        p=b'# synthetic comment\r\n\r\n'+plan().replace(b'\n',b'\r\n');self.assertEqual(self.run_cli(p=p)[0],0)
    def test_disjoint_tiles_and_overlap(self):
        s1=schem(2,5,4,{(1,1,2):STATE});other=self.root/'tile2.schem';other.write_bytes(schem(4,5,4,{(0,1,2):STATE,(1,0,2):STONE}))
        args=['--schematic',str(other),'--origin','2','3','0'];self.assertEqual(self.run_cli(s=s1,more=args,flags=['--check-gates'])[0],0)
        self.assertEqual(self.run_cli(s=s1,more=['--schematic',str(other),'--origin','1','3','0'])[0],2)
        self.assertEqual(self.run_cli(s=s1,more=['--schematic',str(other)])[0],2)
    def test_gates_optional_conservative(self):
        s=schem(6,5,4,{(1,1,2):STATE,(2,1,2):STATE,(3,0,2):STONE,(3,1,2):STONE})
        self.assertEqual(self.run_cli(s=s)[0],0)
        code,r=self.run_cli(s=s,flags=['--check-gates']);self.assertEqual(code,1);self.assertEqual(r['gate_reasons'],{'clearance_solid':1})
        s=schem(6,5,4,{(1,1,2):STATE,(2,1,2):STATE,(3,1,2):'minecraft:oak_door[facing=north,half=lower,hinge=left,open=true,powered=false]'})
        code,r=self.run_cli(s=s,flags=['--check-gates']);self.assertEqual(code,1);self.assertEqual(r['gate_reasons'],{'clearance_unknown':1,'support_air':1})
    def test_clearance_optional_and_unknown_boundary(self):
        s=schem(6,2,4,{(1,1,2):STATE,(2,1,2):STATE});self.assertEqual(self.run_cli(s=s)[0],0)
        code,r=self.run_cli(s=s,flags=['--check-seat-clearance']);self.assertEqual(code,1);self.assertEqual(r['seat_reasons'],{'clearance_outside':2})
    def test_palette_multibyte_varints_and_uncompressed(self):
        blocks={(i,0,0):f'minecraft:synthetic_{i}' for i in range(130)};blocks[(1,1,2)]=STATE;blocks[(2,1,2)]=STATE
        self.assertEqual(self.run_cli(s=schem(135,5,4,blocks,compressed=False))[0],0)
    def test_malformed_nbt_gzip_and_varint(self):
        good=schem(6,5,4,{(1,1,2):STATE,(2,1,2):STATE})
        cases=[good[:-3],good+gzip.compress(b'x'),good+b'junk',schem(6,5,4,{},version=3),schem(6,5,4,{},data_version=0),schem(6,5,4,{},raw_data=b'\x80\x00'*120),schem(6,5,4,{},raw_data=b'\x07'*120),schem(6,5,4,{},raw_data=b'\x00'*119),schem(6,5,4,{},raw_data=b'\x00'*121),schem(6,5,4,{},extra=num('Version',2))]
        for s in cases:
            with self.subTest(s=s[:15]):self.assertEqual(self.run_cli(s=s)[0],2)
    def test_dimension_and_volume_caps(self):
        for s in (schem(513,1,1,{},raw_data=b''),schem(300,100,100,{},raw_data=b''),schem(0,1,1,{},raw_data=b'')):
            self.assertEqual(self.run_cli(s=s)[0],2)
    def test_redacted_no_coordinates_and_truncated_details(self):
        s=schem(6,5,4,{});code,r=self.run_cli(s=s);self.assertEqual(code,1);self.assertNotIn('examples',r);self.assertNotIn('seat_mismatches_by_sector',r)
        self.assertNotIn('synthetic',json.dumps(r))
        code,r=self.run_cli(s=s,flags=['--details','--max-examples','1']);self.assertEqual(code,1);self.assertEqual(len(r['examples']),1);self.assertTrue(r['examples_truncated'])

if __name__=='__main__':unittest.main(verbosity=2)
