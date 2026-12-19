
from pathlib import Path
import os,json,hashlib,zipfile,io,random,math,gzip,zlib
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent; D=Path.home()/'Downloads'; MC=D/'NekoMC-Paper'
old_meta=json.loads((D/'NekoMC-Casino-Bifaz-Update'/'hashes.json').read_text())
base=D/'NekoMC-Casino-Bifaz-Update'/old_meta['packName']
assert hashlib.sha1(base.read_bytes()).hexdigest()==old_meta['sha1']
game=Path(os.environ['APPDATA'])/'.minecraft/versions/26.4/26.4.jar'
candidates=['cut_red_sandstone','end_stone_bricks','polished_blackstone_bricks','red_nether_bricks','chiseled_resin_bricks']
def state(c):return f'assets/minecraft/blockstates/{c}.json'
def item(c):return f'assets/minecraft/items/{c}.json'
with zipfile.ZipFile(base) as old,zipfile.ZipFile(game) as v:
 reserved=set(old.namelist()); vanilla=set(v.namelist())
 unused={c:('minecraft:'+c).encode() for c in candidates if state(c) not in reserved and item(c) not in reserved and state(c) in vanilla and item(c) in vanilla}
regions=sorted(p for w in MC.glob('world*') if w.is_dir() for p in w.rglob('*.mca') if p.parent.name=='region')
assert regions
checked=0
for region in regions:
 parts=region.stem.split('.')
 with region.open('rb') as f:
  header=f.read(4096);assert len(header)==4096,region.name
  for i in range(1024):
   off=int.from_bytes(header[4*i:4*i+3],'big')
   if not off:continue
   f.seek(off*4096)
   ln=int.from_bytes(f.read(4),'big');typ=int.from_bytes(f.read(1),'big')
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
   for c,n in list(unused.items()):
    if len(n).to_bytes(2,'big')+n in data: del unused[c]
   checked+=1
car=next(c for c in candidates if c in unused)
print(f'PASS: {car} unused in {checked} saved chunks ({len(regions)} region files)',flush=True)

N=64; FR=24; T=math.tau
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def js(data):return (json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
def mix(a,b,t):
 t=max(0,min(1,t));return tuple(round((1-t)*x+t*y) for x,y in zip(a,b))
def wrap(t):return (t+.5)%1-.5
def bell(d,w):return math.exp(-((d/w)**2))
def smooth(a,b,v):
 t=max(0,min(1,(v-a)/(b-a)));return t*t*(3-2*t)
def field(seed):
 rng=random.Random(seed)
 grids=[(i,[[rng.random() for j in range(i)] for k in range(i)]) for i in [3,6,12,24]]
 def fn(x,y):
  o=0
  for (size,g),w in zip(grids,(.54,.25,.145,.065)):
   fx=x*size;fy=y*size;a=math.floor(fx);b=math.floor(fy)
   s=smooth(0,1,fx-a);t=smooth(0,1,fy-b);a%=size;b%=size
   c=(a+1)%size;d=(b+1)%size
   o+=w*((1-t)*((1-s)*g[b][a]+s*g[b][c])+t*((1-s)*g[d][a]+s*g[d][c]))
  return o
 return fn
noise=field(800);detail=field(8511);vort=field(7412)
def nebula(i,j,var):
 x=(i+.5)/N;y=(j+.5)/N
 border=smooth(0,.25,min(x,1-x,y,1-y))
 sw=.1*math.sin(T*x)+.07*math.sin(T*(2*x+2*y))+.065*(noise(x,y)-.5)
 th=wrap(y-x-.20-sw+border*(.173*math.sin(T*(x*(1+.11*var)+y*.55)+var*1.83)+.077*math.cos(T*(2*x-y)+var*1.2)))
 b=(vort(x*2+.18+var*.21,y*2+var*.12)-.5)*.56*border
 xx=x+.34*(detail(x,y)-.5)+border*.19*math.sin(var*1.2); yy=y+.48*(noise(x,y)-.5)+b
 nub=noise(xx,yy); sub=detail(xx+.11,yy-.20)
 g=bell(th,.235)*(.18+.82*smooth(.28,.66,nub))
 strand=bell(th-.055-.18*(nub-.5),.087)*smooth(.35,.68,sub)
 ridge=bell(th+.045+.11*math.sin(T*(2*x+y))+.06*(nub-.5),.11)*smooth(.36,.77,vort(xx,yy))
 col=mix((4,5,17),(39,18,77),g*.86+ridge*.19)
 col=mix(col,(128,49,188),strand*.98+g*smooth(.40,.76,sub)*.24)
 col=mix(col,(36,143,224),ridge*.89+g*.25*smooth(.49,.72,detail(y,x)))
 knots=smooth(.52,.75,nub+strand*.07)*strand
 col=mix(col,(181,82,209),knots*.75)
 return col, .006+.02*g+.06*strand
def stars(var):
 r=random.Random(3107+var*29)
 pts=[]
 for k in range(145):
  x=r.randrange(2,N-2); y=r.randrange(2,N-2)
  brightness=r.uniform(.16,.76) if k<22 else r.uniform(.08,.30)
  c=r.choice([(152,192,255),(221,219,253),(247,179,232),(161,231,247)])
  pts.append((x,y,brightness,c,r.random()*T,k<5))
 return pts
def make(var):
 pix=[nebula(i,j,var) for j in range(N) for i in range(N)]
 pts=stars(var); frames=[]
 for phase in range(FR):
  a=T*phase/FR
  frame=Image.new('RGB',(N,N)); out=[]
  for k,(rgb,b) in enumerate(pix):
   x=k%N/N;y=k//N/N
   shift=1+b*math.sin(a+T*(x-y))+.012*math.cos(2*a+T*y)
   out.append(tuple(round(i*shift) for i in rgb))
  frame.putdata(out)
  for x,y,v,c,start,cross in pts:
   strength=v*(.77+.23*math.sin(a+start))
   frame.putpixel((x,y),mix(frame.getpixel((x,y)),c,strength))
   if cross:
    for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]:
     at=(x+dx,y+dy)
     frame.putpixel(at,mix(frame.getpixel(at),c,strength*.30))
  frames.append(frame)
 return frames
frames=[make(i) for i in range(4)]
stone=Image.new('RGB',(32,32)); rr=random.Random(734)
for y in range(32):
 for x in range(32):
  a=rr.uniform(-3,3)+math.cos(x*.6+y*.42)*2
  stone.putpixel((x,y),(round(21+a),round(21+a),round(33+a)))
assets={}
def path(n):return 'assets/nekomc/textures/block/firmamento_'+n+'.png'
assets[path('canto')]=png(stone)
def geometry(names,emission=None):
 result={'from':[0,0,0],'to':[16,16,16],'faces':{n:{'texture':'#sky' if n=='down' else '#stone','cullface':n} for n in names}}
 if emission is not None:result.update({'light_emission':emission,'shade':False})
 return result
models=[]
for v,f in enumerate(frames):
 name='nekomc:block/firmamento_'+str(v+1)
 strip=Image.new('RGB',(N,N*FR))
 for k,frame in enumerate(f):strip.paste(frame,(0,k*N))
 p=path(str(v+1)); assets[p]=png(strip)
 assets[p+'.mcmeta']=js({'animation':{'frametime':5,'interpolate':True,'width':N,'height':N}})
 model={'parent':'minecraft:block/block','ambientocclusion':False,'textures':{'stone':'nekomc:block/firmamento_canto','sky':name,'particle':'nekomc:block/firmamento_canto'},'elements':[geometry(['up','north','south','west','east']),geometry(['down'],13)]}
 assets['assets/nekomc/models/block/firmamento_'+str(v+1)+'.json']=js(model)
 models.append({'model':name})
with zipfile.ZipFile(game) as v:
 assert set(json.loads(v.read(state(car)))['variants'])=={''}
assets[state(car)]=js({'variants':{'':models}})
assets[item(car)]=js({'model':{'type':'minecraft:model','model':models[0]['model']}})
for locale in ('es_es','es_mx','en_us'):
 p='assets/minecraft/lang/'+locale+'.json'
 data={f'block.minecraft.{car}':'Firmamento Galaxy' if locale.startswith('es_') else 'Galaxy Firmament'}
 if p in reserved:
  with zipfile.ZipFile(base) as prev:prior=json.loads(prev.read(p))
  assert not set(prior)&set(data)
  prior.update(data);data=prior
 assets[p]=js(data)
assert set(reserved)&set(assets)<= {f'assets/minecraft/lang/{loc}.json' for loc in ('es_es','es_mx','en_us')}
sheet=Image.new('RGB',(1120,686),'#0a0a13'); g=ImageDraw.Draw(sheet)
font=lambda s,b=False:ImageFont.truetype(r'C:\Windows\Fonts\segoeui'+('b' if b else '')+'.ttf',s)
g.text((41,25),'NEKOMC  /  DIAMOND INTERIORES',fill='#ac92ec',font=font(18,True))
g.text((39,53),'Firmamento Galaxy',fill='#e8eeff',font=font(55,True))
g.text((43,126),'Nebulosa violeta, azul eléctrico y estrellas que titilan despacio.',fill='#a6a8c8',font=font(21))
r=random.Random(61)
layout=[r.randrange(4) for _ in range(18)]
def sample(k):
 layer=Image.new('RGB',(6*N,3*N))
 for i,x in enumerate(layout):layer.paste(frames[x][k],(i%6*N,i//6*N))
 return layer
g.rectangle((47,167,1072,682),outline='#302d5d',width=1)
sheet.paste(sample(4).resize((1024,512),Image.Resampling.NEAREST),(48,168))
sheet.save(R/'Vista-Firmamento-Galaxy.png')
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/'output.zip','w',zipfile.ZIP_DEFLATED) as z:
 for k in old.namelist():
  if k not in assets:z.writestr(k,old.read(k))
 for k,b in assets.items():z.writestr(k,b)
h=hashlib.sha1((R/'output.zip').read_bytes()).hexdigest()
name='NekoMC-Furniture-Firmamento-Galaxy-'+h[:12]+'.zip';(R/'output.zip').replace(R/name)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/name) as new:
 assert not new.testzip()
 assert all(old.read(k)==new.read(k) for k in old.namelist() if k not in assets)
 for p in set(old.namelist())&set(assets):
  prior=json.loads(old.read(p));now=json.loads(new.read(p))
  assert all(now[k]==v for k,v in prior.items())
 for v in range(4):
  assert frames[v][0].tobytes()!=frames[v][7].tobytes()
  assert json.loads(new.read(path(str(v+1))+'.mcmeta'))['animation']['interpolate']
  assert Image.open(io.BytesIO(new.read(path(str(v+1))))).size==(N,N*FR)
(R/'hashes.json').write_bytes(js({'oldSha1':old_meta['sha1'],'compatible':[old_meta['sha1']]+old_meta['compatible'],'sha1':h,'sha256':hashlib.sha256((R/name).read_bytes()).hexdigest(),'packName':name,'carrier':car}))
print('PASS: cumulative assets, animated 4 variants, 24 frames, bottom-only visual glow:',name)


