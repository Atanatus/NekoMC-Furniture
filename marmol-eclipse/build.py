
from pathlib import Path
import os,json,hashlib,zipfile,io,random,math,gzip,zlib,struct
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
R=Path(__file__).parent; D=Path.home()/'Downloads'
OLD='aa2427d5256522e49e8152587fea732ea5a882da'
base=D/'NekoMC-Kairo-RS-Update/NekoMC-Furniture-Kairo-RS-aa2427d52565.zip'
worldroot=D/'NekoMC-Paper'
assert hashlib.sha1(base.read_bytes()).hexdigest()==OLD
assert 'resource-pack-sha1='+OLD in (worldroot/'server.properties').read_text(encoding='utf-8')
game=Path(os.environ['APPDATA'])/'.minecraft/versions/26.4/26.4.jar'
car='waxed_oxidized_cut_copper_slab'; key='marmol_eclipse'
V='assets/minecraft/blockstates/'+car+'.json'
candidates=['waxed_oxidized_cut_copper_slab','waxed_exposed_cut_copper_slab','waxed_cut_copper_slab','end_stone_brick_slab','red_nether_brick_slab','cut_red_sandstone_slab','smooth_red_sandstone_slab','resin_brick_slab','mud_brick_slab','polished_andesite_slab','smooth_quartz_slab']
with zipfile.ZipFile(base) as z:
 candidates=[c for c in candidates if 'assets/minecraft/blockstates/'+c+'.json' not in z.namelist()]
remaining={c:('minecraft:'+c).encode() for c in candidates}
regions=sorted(p for w in worldroot.glob('world*') if w.is_dir() for p in w.rglob('*.mca') if p.parent.name=='region')
assert regions, 'No regions found'
checked=0
for region in regions:
 parts=region.stem.split('.')
 if len(parts)!=3:raise ValueError(region.name)
 with region.open('rb') as f:
  header=f.read(4096)
  assert len(header)==4096,region
  for i in range(1024):
   off=int.from_bytes(header[4*i:4*i+3],'big')
   if not off:continue
   f.seek(off*4096)
   ln=int.from_bytes(f.read(4),'big'); typ=int.from_bytes(f.read(1),'big')
   if typ&128:
    cx,cz=int(parts[1])*32+i%32,int(parts[2])*32+i//32
    packed=region.with_name(f'c.{cx}.{cz}.mcc').read_bytes();typ&=127
   else:
    assert ln>1 and ln<=header[4*i+3]*4096-4,(region,i,ln)
    packed=f.read(ln-1)
   if typ==2:data=zlib.decompress(packed)
   elif typ==1:data=gzip.decompress(packed)
   elif typ==3:data=packed
   else:raise ValueError(f'Unsupported compression {typ}: {region}')
   assert data[:1]==b'\x0a'
   for c,term in list(remaining.items()):
    if term in data: del remaining[c]
   checked+=1
assert remaining,'No safe candidate left'
print('Unused carriers:',list(remaining),flush=True)
car=next(iter(remaining))
V='assets/minecraft/blockstates/'+car+'.json'
print(f'PASS: {car} absent from {checked} saved chunks across {len(regions)} land region files',flush=True)
N=64; T=math.tau
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def js(data):return (json.dumps(data,indent=2)+'\n').encode()
def mix(a,b,t):
 t=max(0,min(1,t));return tuple(round((1-t)*x+t*y) for x,y in zip(a,b))
def wrap(t):return (t+.5)%1-.5
def bell(d,w):return math.exp(-((d/w)**2))
def smooth(a,b,v):
 t=max(0,min(1,(v-a)/(b-a)));return t*t*(3-2*t)
def marble(var):
 im=Image.new('RGB',(N,N)); rr=random.Random(301+var)
 for j in range(N):
  for i in range(N):
   x=(i+.5)/N;y=(j+.5)/N
   fade=(math.sin(math.pi*x)*math.sin(math.pi*y))**2
   ridge=x+.11+.068*math.sin(T*x)+.032*math.sin(T*(3*x+.12))+.014*math.sin(T*(8*x+.4))+.007*math.sin(T*(15*x+.23))
   f=wrap(y-ridge-fade*(.135*math.sin(T*(x*(1+var*.23)-y*(.8+var*.24)+var*.22))+.047*math.cos(T*(3*x-2*y+var*.29))))
   fold=.58*math.sin(T*(x+y+.08*math.sin(T*y)))+.38*math.sin(T*(2*x-y+.05*math.cos(T*(5*x+y))))+.2*math.cos(T*(4*x+3*y))
   fold+=fade*.7*math.sin(T*(x*3.1+y*(var+1.1)+var*.33))
   gloss=bell(f+.055+.024*math.sin(T*(3*x+y)),.045)*.55
   b=smooth(-.7,.85,fold)*.55+bell(f+.105,.038)*.18+gloss*.43
   col=mix((8,8,11),(34,31,37),b)
   col=mix(col,(57,51,55),bell(f+.10+.026*math.cos(T*(3*x+y)),.011)*.34)
   d2=f-.115-.063*math.sin(T*(x+.28))-.018*math.sin(T*(6*x-y))+fade*.073*math.sin(T*(2*x+y+var*.3))
   d3=f+.128+.046*math.sin(T*(x+.42))+.010*math.sin(T*(9*x+2*y))
   presence=smooth(-.3,.52,math.sin(T*(x+.17))+.42*math.sin(T*(4*x+.1)))
   p3=smooth(-.05,.74,math.sin(T*(x-.3))+.29*math.cos(T*(6*x+y)))
   # Main gold fissure with shaded bronze edges, secondary hairlines and tiny champagne flashes.
   aura=max(bell(f,.018),bell(d2,.015)*presence*.47,bell(d3,.016)*p3*.43)
   core=max(bell(f,.0067+.0042*(.5+.5*math.sin(T*(5*x+y)))),bell(d2,.0068)*presence*.62,bell(d3,.0062)*p3*.55)
   glint=smooth(.2,1.05,.60*math.sin(T*(5*x+.23+fade*var*.46))+.3*math.sin(T*(17*x+2*y))+.28*math.cos(T*(25*x-4*y)))
   col=mix(col,(125,78,37),aura*.48)
   col=mix(col,mix((163,106,52),(247,211,142),glint*.93),core*.97)
   grain=(rr.random()-.5)*3*fade
   im.putpixel((i,j),tuple(max(0,min(255,round(v+grain))) for v in col))
 return im
top=[marble(i) for i in range(4)]
adds={}
def assets(kind,name,ext):return 'assets/nekomc/'+kind+'/block/'+name+'.'+ext
models=[]
for v,im in enumerate(top):
 name=key+'_'+str(v+1)
 adds[assets('textures',name,'png')]=png(im)
 adds[assets('models',name,'json')]=js({'parent':'minecraft:block/cube_all','textures':{'all':'nekomc:block/'+name}})
 models.append({'model':'nekomc:block/'+name,'weight':1})
with zipfile.ZipFile(game) as z: vanilla=json.loads(z.read(V))
bs=json.loads(json.dumps(vanilla))
assert set(bs['variants'])=={'type=top','type=bottom','type=double'}
bs['variants']['type=double']=models
adds[V]=js(bs)
# Make a material presentation, not an in-game screenshot.
sheet=Image.new('RGB',(1200,675),'#0c0a0c'); draw=ImageDraw.Draw(sheet)
font=lambda s,b=False:ImageFont.truetype(r'C:\Windows\Fonts\segoeui'+('b' if b else '')+'.ttf',s)
draw.text((47,31),'NEKOMC   /   DIAMOND INTERIORES',fill='#bb945b',font=font(18,True))
draw.text((45,54),'Mármol Eclipse',fill='#f8e9d1',font=font(58,True))
draw.text((47,133),'Negro pulido · vetas de oro viejo · cuatro variantes',fill='#b9a296',font=font(20))
grid=Image.new('RGB',(384,192)); rr=random.Random(743)
for y in range(0,192,64):
 for x in range(0,384,64):grid.paste(top[rr.randrange(4)],(x,y))
draw.rectangle((46,186,817,573),outline='#a37e4b',width=1)
sheet.paste(grid.resize((768,384),Image.Resampling.NEAREST),(48,188))
cube=top[1]
def proj(pts,texture):
 dest=[(float(x),float(y)) for x,y in pts]
 # Pillow QUAD maps a rectangle to a quad via inverse homogeneous transform.
 import itertools
 src=[(0.,0.),(64.,0.),(64.,64.),(0.,64.)]
 M=[]
 for (x,y),(u,v) in zip(dest,src):
  M += [[x,y,1.,0.,0.,0.,-x*u,-y*u,u],[0.,0.,0.,x,y,1.,-x*v,-y*v,v]]
 for i in range(8):
  j=max(range(i,8),key=lambda j:abs(M[j][i])); M[j],M[i]=M[i],M[j]
  piv=M[i][i];M[i]=[z/piv for z in M[i]]
  for j in range(8):
   if j!=i:
    carry=M[j][i];M[j]=[a-carry*b for a,b in zip(M[j],M[i])]
 warp=texture.transform(sheet.size,Image.Transform.PERSPECTIVE,tuple(p[-1] for p in M),Image.Resampling.NEAREST)
 mask=Image.new('L',sheet.size);ImageDraw.Draw(mask).polygon(pts,fill=255)
 sheet.paste(warp,(0,0),mask)
proj([(852,337),(999,420),(999,562),(852,478)],ImageEnhance.Brightness(cube).enhance(.76))
proj([(999,420),(1146,337),(1146,478),(999,562)],ImageEnhance.Brightness(top[2]).enhance(.57))
proj([(999,255),(1146,337),(999,420),(852,337)],cube)
draw.line([(852,337),(999,255),(1146,337),(999,420),(852,337),(852,478),(999,562),(1146,478),(1146,337)],fill='#675039',width=1)
draw.text((48,608),'MUESTRA DE 6 × 3 BLOQUES',fill='#b89a70',font=font(16,True))
sheet.save(R/'Vista-Marmol-Eclipse.png')
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/'pack.zip','w',zipfile.ZIP_DEFLATED) as z:
 assert not set(old.namelist())&set(adds)
 for n in old.namelist():z.writestr(n,old.read(n))
 for n,b in adds.items():z.writestr(n,b)
h=hashlib.sha1((R/'pack.zip').read_bytes()).hexdigest()
name='NekoMC-Furniture-Marmol-Eclipse-'+h[:12]+'.zip'
(R/'pack.zip').replace(R/name)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/name) as new:
 assert not new.testzip()
 assert all(old.read(n)==new.read(n) for n in old.namelist())
 assert all(json.loads(new.read(V))['variants'][k]==vanilla['variants'][k] for k in ('type=top','type=bottom'))
 assert set(new.namelist())-set(old.namelist())==set(adds)
(R/'hashes.json').write_bytes(js({'oldSha1':OLD,'sha1':h,'sha256':hashlib.sha256((R/name).read_bytes()).hexdigest(),'packName':name,'carrier':car}))
print('PASS: native single slabs unchanged; all prior pack entries unchanged. '+name)

