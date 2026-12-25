"""Conservative, read-only Sponge v2 to Verificar-Circulacion v29 JSON adapter."""
from pathlib import Path
from dataclasses import dataclass
from array import array
import argparse, io, json, re, struct, sys, zlib

MAX_COMPRESSED=8_000_000
MAX_NBT=32_000_000
MAX_VOLUME=2_000_000
MAX_TAGS=200_000
MAX_GRID=100_000
LABEL=re.compile(r'[A-Za-z0-9_-]{1,48}')
AIR={'minecraft:air','minecraft:cave_air','minecraft:void_air'}
# Full, stationary, explicitly reviewed cubes. Exact state strings only.
# No doors, slabs, stairs, fences, fluids, tile entities or unknown/custom IDs.
SOLID={'minecraft:'+x for x in ('stone','smooth_stone','cobblestone','stone_bricks','bricks','quartz_block','smooth_quartz','white_concrete','gray_concrete','black_concrete','light_gray_concrete','sandstone','smooth_sandstone','polished_andesite','polished_diorite','polished_granite','oak_planks','spruce_planks','birch_planks','dark_oak_planks','acacia_planks','jungle_planks','cherry_planks','mangrove_planks','obsidian','bedrock','glass','deepslate_bricks','polished_deepslate')}

def check(ok,msg):
    if not ok: raise ValueError(msg)

def get_nbt_bytes(raw):
    check(len(raw)<=MAX_COMPRESSED,'Compressed/input byte cap')
    if raw.startswith(b'\x1f\x8b'):
        d=zlib.decompressobj(31);data=d.decompress(raw,MAX_NBT+1)
        check(len(data)<=MAX_NBT and not d.unconsumed_tail,'Decompressed byte cap')
        check(d.eof and not d.unused_data,'Truncated or trailing/concatenated gzip stream')
        return data
    return raw

class Reader:
    def __init__(self,data):self.f=io.BytesIO(data);self.tags=0
    def read(self,n):
        check(0<=n<=MAX_NBT,'Invalid NBT length');v=self.f.read(n);check(len(v)==n,'Truncated NBT');return v
    def n(self,fmt):return struct.unpack('>'+fmt,self.read(struct.calcsize('>'+fmt)))[0]
    def string(self):return self.read(self.n('H')).decode('utf-8','strict')
    def length(self,limit):
        n=self.n('i');check(0<=n<=limit,'NBT array/list cap or negative length');return n
    def payload(self,t,depth=0):
        self.tags+=1;check(self.tags<=MAX_TAGS and depth<=24,'NBT tag/depth cap')
        if t in (1,2,3,4,5,6):return self.n({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
        if t==7:return self.read(self.length(MAX_NBT))
        if t==8:return self.string()
        if t==9:
            subtype,n=self.n('B'),self.length(MAX_TAGS);check((1<=subtype<=12) or (subtype==0 and n==0),'Invalid NBT list type')
            return [self.payload(subtype,depth+1) for _ in range(n)]
        if t==10:
            d={}
            while (type_id:=self.n('B'))!=0:
                name=self.string();check(name not in d,'Duplicate NBT compound key');d[name]=(type_id,self.payload(type_id,depth+1))
            return d
        if t in (11,12):
            n=self.length(MAX_TAGS);fmt='i' if t==11 else 'q';return [self.n(fmt) for _ in range(n)]
        raise ValueError('Unknown NBT tag')
    def parse(self):
        check(self.n('B')==10,'NBT root must be compound');self.string();root=self.payload(10);check(not self.f.read(1),'Trailing NBT bytes');return root

def field(compound,key,t,optional=False):
    if optional and key not in compound:return None
    check(key in compound and compound[key][0]==t,'Missing/wrong NBT field: '+key);return compound[key][1]

def varints(data,volume,palette):
    result=array('I');value=shift=0
    for b in data:
        check(shift<35,'Overlong BlockData varint');value|=(b&127)<<shift
        if b&128:shift+=7;continue
        check(value<=2147483647 and value in palette,'Invalid/unknown palette index')
        check(shift==0 or value >= (1<<shift),'Noncanonical BlockData varint')
        result.append(value);check(len(result)<=volume,'Too many BlockData values');value=shift=0
    check(shift==0 and len(result)==volume,'Truncated or wrong BlockData volume')
    return result

@dataclass
class Schematic:
    width:int; height:int; length:int; palette:dict; data:array
    def block(self,x,y,z):return self.palette[self.data[x+z*self.width+y*self.width*self.length]]

def load_schematic(raw):
    root=Reader(get_nbt_bytes(raw)).parse()
    check(field(root,'Version',3)==2,'Only Sponge schematic v2 supported')
    w,h,l=(field(root,key,2) for key in ('Width','Height','Length'))
    check(1<=w<=512 and 1<=h<=512 and 1<=l<=512 and w*h*l<=MAX_VOLUME,'Schematic dimensions/volume cap')
    # Stored entities may occupy arbitrary space, so reject rather than infer empty air.
    for key in ('Entities','BlockEntities','TileEntities'):
        values=field(root,key,9,optional=True);check(not values,'Entity/block-entity occupancy is not modelled; reject schematic')
    off=field(root,'Offset',11,optional=True);check(off is None or len(off)==3,'Invalid Offset')
    pm=field(root,'PaletteMax',3);pal_raw=field(root,'Palette',10);palette={}
    check(1<=pm<=65536 and 1<=len(pal_raw)<=pm,'Invalid palette size')
    for state,(t,i) in pal_raw.items():
        check(t==3 and 0<=i<pm and i not in palette and bool(re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_/.-]+(?:\[[a-z0-9_=,.-]+\])?',state)),'Invalid palette entry');palette[i]=state
    check(max(palette)+1==pm,'PaletteMax inconsistent')
    data=varints(field(root,'BlockData',7),w*h*l,palette)
    return Schematic(w,h,l,palette,data)

def exact(d,keys):check(isinstance(d,dict) and set(d)==set(keys),'Unexpected or missing manifest fields')
def label(s):check(isinstance(s,str) and LABEL.fullmatch(s),'Invalid floor label');return s

def make_grid(schem,manifest):
    exact(manifest,('version','floors','links','routes'));check(type(manifest['version']) is int and manifest['version']==1,'Unsupported manifest version')
    fs=manifest['floors'];check(isinstance(fs,list) and 1<=len(fs)<=24 and len(fs)*schem.width*schem.length<=MAX_GRID,'Grid floor/cell cap')
    check(isinstance(manifest['links'],list) and len(manifest['links'])<=256 and isinstance(manifest['routes'],list) and 1<=len(manifest['routes'])<=64,'Link/route count')
    floors=[];ids=set();ys=set();counts={'.':0,'#':0,'O':0}
    for f in fs:
        exact(f,('id','feet_y','headroom'));name=label(f['id']);y=f['feet_y'];room=f['headroom']
        check(name not in ids and type(y) is int and type(room) is int and 2<=room<=8 and 1<=y and y+room<=schem.height and y not in ys,'Duplicate/invalid floor, unsupported floor or headroom outside schematic')
        ids.add(name);ys.add(y);rows=[]
        for z in range(schem.length):
            row=[]
            for x in range(schem.width):
                support=schem.block(x,y-1,z);body=[schem.block(x,y+i,z) for i in range(room)]
                if support in SOLID and all(b in AIR for b in body):tile='.'
                elif support not in SOLID|AIR or any(b not in SOLID|AIR for b in body):tile='O'
                else:tile='#' # Unknown, fluid, non-full/dynamic, light etc. Never traversable.
                counts[tile]+=1;row.append(tile)
            rows.append(''.join(row))
        floors.append({'id':name,'grid':rows})
    # Preserve only exact explicit caller declarations; never infer or activate vertical connectivity.
    return {'version':1,'floors':floors,'links':manifest['links'],'routes':manifest['routes']},counts

def pairs(items):
    d={}
    for k,v in items:check(k not in d,'Duplicate JSON key');d[k]=v
    return d

def read_bounded(path,cap):
    with path.open('rb') as f:raw=f.read(cap+1)
    check(len(raw)<=cap,'Input byte limit');return raw

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('schematic',type=Path);p.add_argument('manifest',type=Path);p.add_argument('--redacted',action='store_true');args=p.parse_args()
    try:
        schem=load_schematic(read_bounded(args.schematic,MAX_COMPRESSED))
        manifest=json.loads(read_bounded(args.manifest,MAX_COMPRESSED).decode('utf-8'),object_pairs_hook=pairs)
        grid,counts=make_grid(schem,manifest)
        print(json.dumps({'status':'GRID_ONLY','floors':len(grid['floors']),'clear':counts['.'],'blocked':counts['#'],'unknown_blocked':counts['O'],'runtime_review_required':True} if args.redacted else grid,indent=2));return 0
    except (OSError,ValueError,TypeError,zlib.error,RecursionError) as e:
        print(json.dumps({'status':'REJECTED','detail':'Invalid/unsupported input' if args.redacted else str(e)}),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
