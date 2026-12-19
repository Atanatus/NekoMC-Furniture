
from pathlib import Path
import os,json,hashlib,zipfile,io,random,math,gzip,zlib
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent; D=Path.home()/'Downloads'; MC=D/'NekoMC-Paper'
old_meta=json.loads((D/'NekoMC-Acero-Feria-Update'/'hashes.json').read_text())
base=D/'NekoMC-Acero-Feria-Update'/old_meta['packName']
assert hashlib.sha1(base.read_bytes()).hexdigest()==old_meta['sha1']
game=Path(os.environ['APPDATA'])/'.minecraft/versions/26.4/26.4.jar'
candidates=[c+'_glazed_terracotta' for c in ('magenta','purple','pink','lime','light_blue','cyan','blue','yellow','orange','green','brown','red','light_gray','gray','black','white')]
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
N=64; T=math.tau
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def js(data):return (json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
def mix(a,b,t):
 t=max(0,min(1,t));return tuple(round((1-t)*x+t*y) for x,y in zip(a,b))
def wrap(t):return (t+.5)%1-.5
def bell(d,w):return math.exp(-((d/w)**2))
def smooth(a,b,v):
 t=max(0,min(1,(v-a)/(b-a)));return t*t*(3-2*t)
outer=Image.new('RGB',(N,N));inner=outer.copy();n=random.Random(5111)
# Front: a book-matched fluted ceramic. Ribs run through vertical seams; chevrons are changes in burnish, not grout.
# Back: hand-shaped yellow enamel inlay over petrol-purple lacquer. Flow and colors are periodic at all edges.
for j in range(N):
 for i in range(N):
  x=(i+.5)/N;y=(j+.5)/N
  v=(4*x)%1
  facet=math.sin(math.pi*v)**.66
  bend=math.cos(T*(2*x+y))*.48+math.cos(T*(2*x-y))*.34
  c=mix((18,17,28),(53,44,66),facet*.73+bend*.18)
  c=mix(c,(105,86,118),bell(wrap(v-.28),.135)*.35)
  c=mix(c,(73,50,103),bell(wrap(v-.71),.06)*.23)
  c=mix(c,(10,10,17),bell(wrap(v-.995),.075)*.65)
  small=1.6*math.cos(T*(x*9-y*3))+1.1*(n.random()-.5)
  outer.putpixel((i,j),tuple(max(0,min(255,round(a+small))) for a in c))
  wave=.59+.137*math.sin(T*(x+.035))+.06*math.sin(T*(2*x-.16))+.021*math.cos(T*(4*x+.13))
  width=.027+.031*(.5+.5*math.sin(T*(x+.24)))**2
  d=wrap(y-wave)
  flow=.52+.21*math.cos(T*(x+y))+.19*math.sin(T*(2*x-y+.07))+.08*math.cos(T*(3*x+2*y))
  p=mix((32,14,72),(111,40,164),flow)
  p=mix(p,(141,61,191),bell(d+.18+.047*math.sin(T*(x+.18)),.108)*.39)
  p=mix(p,(28,12,55),bell(d-width-.026,.023)*.6)
  p=mix(p,(170,105,159),bell(d+width+.012,.014)*.44)
  enamel=mix((177,125,32),(248,205,61),smooth(-width,width,-d)*.65+.21*math.cos(T*(x+.06)))
  enamel=mix(enamel,(255,227,111),bell(d+.63*width,.012)*(.36+.2*math.cos(T*x)))
  p=mix(p,enamel,1-smooth(width-.006,width+.013,abs(d)))
  # Offset yellow pinstripe, separated from ribbon by deliberate negative space.
  dr=d+.122+.046*math.sin(T*(x-.06))
  p=mix(p,(224,180,69),bell(dr,.009)*smooth(-.2,.60,math.cos(T*(x-.19)))*.79)
  fine=1.3*(n.random()-.5)+.39*math.sin(T*(x*22+y*8))
  inner.putpixel((i,j),tuple(max(0,min(255,round(a+fine))) for a in p))
edge=Image.new('RGB',(N,N))
for j in range(N):
 for i in range(N):
  x=(i+.5)/N;y=(j+.5)/N
  if i<N//2:
   v=2.2*math.sin(T*(y*2+x*7))+1.2*math.cos(T*(x*12+y*9))
   rgb=(round(36+v),round(32+v),round(48+v))
  else:
   v=6*math.cos(T*(4*x+y))+5*math.sin(T*y)
   rgb=(round(79+v),round(30+v/2),round(125+v))
  if i==N//2-2:rgb=(25,20,37)
  if i==N//2-1:rgb=(161,119,51)
  if i==N//2:rgb=(215,169,68)
  if i==N//2+1:rgb=(104,63,49)
  edge.putpixel((i,j),rgb)
mirror=edge.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
cap=edge.transpose(Image.Transpose.TRANSPOSE) # exterior band at north, visible on top
under=cap.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
root='nekomc:block/casino_bifaz_'
assets={}
for name,im in [('fachada',outer),('sala',inner),('canto',edge),('canto_inverso',mirror),('superior',cap),('inferior',under)]:
 assets[f'assets/nekomc/textures/block/casino_bifaz_{name}.png']=png(im)
M='nekomc:block/casino_bifaz'
faces={'north':'fachada','south':'sala','west':'canto','east':'canto_inverso','up':'superior','down':'inferior','particle':'sala'}
assets['assets/nekomc/models/block/casino_bifaz.json']=js({'parent':'minecraft:block/cube','textures':{k:root+v for k,v in faces.items()}})
# Model's north face is the exterior. Vanilla JSON rotation Y clockwise maps north -> east -> south -> west.
variants={f'facing={dir}':{'model':M,**({'y':y} if y else {})} for dir,y in [('north',0),('east',90),('south',180),('west',270)]}
with zipfile.ZipFile(game) as v:
 assert set(json.loads(v.read(state(car)))['variants'])==set(variants)
assets[state(car)]=js({'variants':variants})
assets[item(car)]=js({'model':{'type':'minecraft:model','model':M}})
for locale in ('es_es','es_mx','en_us'):
 p='assets/minecraft/lang/'+locale+'.json'
 data={f'block.minecraft.{car}':'Casino Bifaz' if locale.startswith('es_') else 'Casino Duplex'}
 if p in reserved:
  with zipfile.ZipFile(base) as prev:prior=json.loads(prev.read(p))
  assert not set(prior)&set(data)
  prior.update(data);data=prior
 assets[p]=js(data)
assert set(reserved)&set(assets)<= {f'assets/minecraft/lang/{loc}.json' for loc in ('es_es','es_mx','en_us')}
# Sample walls with repeating tile and a thin section so the two faces are explicit.
sheet=Image.new('RGB',(1280,655),'#14101b'); g=ImageDraw.Draw(sheet)
font=lambda s,b=False:ImageFont.truetype(r'C:\Windows\Fonts\segoeui'+('b' if b else '')+'.ttf',s)
g.text((50,28),'NEKOMC  /  DIAMOND ARQUITECTURA',fill='#bc9cc7',font=font(18,True))
g.text((46,52),'Casino Bifaz',fill='#f3e7d5',font=font(60,True))
g.text((50,125),'Dos acabados cerámicos, una sola pared.',fill='#baa9cb',font=font(23))
def repeat(im,w,h):
 layer=Image.new('RGB',(im.width*w,im.height*h))
 for a in range(w):
  for b in range(h):layer.paste(im,(a*im.width,b*im.height))
 return layer
for x,label,desc,im in [(50,'01 · FACHADA','Cerámica ahumada estriada',outer),(664,'02 · INTERIOR','Esmalte violeta y amarillo azafrán',inner)]:
 g.rounded_rectangle((x,188,x+563,552),radius=12,fill='#1b1723',outline='#3e354e')
 g.text((x+15,202),label,fill='#e8ca85',font=font(16,True))
 sheet.paste(repeat(im,4,2).resize((531,256),Image.Resampling.NEAREST),(x+16,237))
 g.text((x+15,507),desc,fill='#eadced',font=font(19))
g.text((50,589),'CANTO DEL BLOQUE',fill='#bc9cc7',font=font(16,True))
sheet.paste(edge.resize((216,32),Image.Resampling.NEAREST),(248,584))
g.text((489,589),'Grafito al exterior · violeta al interior',fill='#baa9cb',font=font(17))
sheet.save(R/'Vista-Casino-Bifaz.png')
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/'output.zip','w',zipfile.ZIP_DEFLATED) as z:
 for k in old.namelist():
  if k not in assets:z.writestr(k,old.read(k))
 for k,b in assets.items():z.writestr(k,b)
h=hashlib.sha1((R/'output.zip').read_bytes()).hexdigest()
name='NekoMC-Furniture-Casino-Bifaz-'+h[:12]+'.zip';(R/'output.zip').replace(R/name)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/name) as new:
 assert not new.testzip()
 assert all(old.read(k)==new.read(k) for k in old.namelist() if k not in assets)
 for p in set(old.namelist())&set(assets):
  prior=json.loads(old.read(p));now=json.loads(new.read(p))
  assert all(now[k]==v for k,v in prior.items())
 assert set(variants)=={'facing=north','facing=east','facing=south','facing=west'}
 assert outer.tobytes()!=inner.tobytes()
(R/'hashes.json').write_bytes(js({'oldSha1':old_meta['sha1'],'compatible':[old_meta['sha1']]+old_meta['compatible'],'sha1':h,'sha256':hashlib.sha256((R/name).read_bytes()).hexdigest(),'packName':name,'carrier':car}))
print('PASS: whole pack retained; 4 directions, north exterior, south interior:',name)

