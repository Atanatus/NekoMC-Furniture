from pathlib import Path
import os,json,hashlib,zipfile,io,random,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent; D=Path.home()/'Downloads'
OLD='179c4e903cd70f6759e2132ce703fe4b48304ec7'
base=D/'NekoMC-Plantas-Update/NekoMC-Furniture-Plantas-179c4e903cd7.zip'
props=D/'NekoMC-Paper/server.properties'
car='waxed_weathered_cut_copper_slab'
key='paseo_feria'
assert hashlib.sha1(base.read_bytes()).hexdigest()==OLD
assert 'resource-pack-sha1='+OLD in props.read_text(encoding='utf-8')
game=Path(os.environ['APPDATA'])/'.minecraft/versions/26.4/26.4.jar'
V='assets/minecraft/blockstates/'+car+'.json'
rng=random.Random(23619)
palette=[(182,150,119),(199,168,132),(170,145,120),(192,161,128)]
joints=[17,8,24,13]
def bytes_png(image):
 q=io.BytesIO();image.save(q,format='PNG');return q.getvalue()
def js(data):return (json.dumps(data,indent=2)+'\n').encode()
def dye(c,off):
 return tuple(max(0,min(255,round(v+off))) for v in c)
# 4 long boards, offset butt joints and muted sun-bleached grain. Edges repeat.
def face(v):
 im=Image.new('RGB',(32,32))
 rr=random.Random(4901+v)
 for k,col in enumerate(palette):
  y0=k*8; seam=joints[k]
  bands=rr.sample(range(2,7),3)
  for y in range(8):
   for x in range(32):
    side=1 if x>seam else -1
    dist=min(x,31-x)
    wash=math.sin(x*math.tau/32+y*.63)*2.1+math.sin(x*math.tau/16-y*.9)*1.45
    off=(rr.random()-.5)*5+wash+((-2 if y in bands else 1)*1.7)
    if 1<y<7:off+=side*min(3,dist)*(1+.12*v)+v*.6*math.sin(x*math.tau/32)
    else:off+=-40 if y==0 else 7
    if y>0 and x==seam:off-=37
    if y>0 and x==seam+1:off+=9
    if 2<y<7 and x in (seam-2,seam+3) and y in (3,6):off-=30
    if 2<=y<=6 and 2<dist and rr.random()<.028:off-=rr.randint(5,11)
    im.putpixel((x,y0+y),dye(col,off))
 # Tiny knots drawn into the boards, not a stamp repeated every tile.
 for k,x in [(v%4,11+v),((v+2)%4,21-v)]:
  if abs(joints[k]-x)<3:continue
  y=k*8+4
  for dx,dy,z in [(-2,0,-12),(-1,0,-22),(0,0,-29),(1,0,-13),(2,0,-7),(-1,-1,-9),(0,-1,-14),(1,1,-9)]:
   im.putpixel((x+dx,y+dy),dye(im.getpixel((x+dx,y+dy)),z))
 return im
top=[face(i) for i in range(4)]
edge=Image.new('RGB',(32,32)); er=random.Random(731)
for y in range(32):
 for x in range(32):
  b=(150,119,90) if (y//4)%2==0 else (161,130,100)
  edge.putpixel((x,y),dye(b,(-18 if y%4==0 else 0)+er.uniform(-6,6)+2*math.sin(x/4+y)))
adds={}
def assets(kind,name,ext):return 'assets/nekomc/'+kind+'/block/'+name+'.'+ext
adds[assets('textures',key+'_lateral','png')]=bytes_png(edge)
models=[]
for v,im in enumerate(top):
 name=key+'_'+str(v+1)
 adds[assets('textures',name,'png')]=bytes_png(im)
 adds[assets('models',name,'json')]=js({'parent':'minecraft:block/cube_bottom_top','textures':{'side':'nekomc:block/'+key+'_lateral','bottom':'nekomc:block/'+key+'_lateral','top':'nekomc:block/'+name}})
 models.append({'model':'nekomc:block/'+name,'weight':1})
with zipfile.ZipFile(game) as z: vanilla=json.loads(z.read(V))
bs=json.loads(json.dumps(vanilla))
assert set(bs['variants'])=={'type=top','type=bottom','type=double'}
bs['variants']['type=double']=models
adds[V]=js(bs)
# Tile sheet and a montage of the texture repeating; no in-game screenshot implied.
sheet=Image.new('RGB',(1280,682),'#fcf3e5'); draw=ImageDraw.Draw(sheet)
font=lambda s,b=False:ImageFont.truetype(r'C:\Windows\Fonts\segoeui'+('b' if b else '')+'.ttf',s)
draw.text((44,26),'NEKOMC  /  PAVIMENTOS',fill='#665044',font=font(18,True))
draw.text((44,53),'Paseo de Feria',fill='#47352b',font=font(50,True))
draw.text((46,118),'Tablas mates de madera clara · veta salada y juntas a matajunta',fill='#6f5c48',font=font(20))
grid=Image.new('RGB',(256,112)); rr=random.Random(712)
for y in range(0,112,32):
 for x in range(0,256,32):grid.paste(top[rr.randrange(4)],(x,y))
sheet.paste(grid.resize((1188,480),Image.Resampling.NEAREST),(46,157))
draw.text((46,647),'VISTA DEL MATERIAL MOSAICADO · 8 BLOQUES DE ANCHO',fill='#665044',font=font(15,True))
sheet.save(R/'Vista-Paseo-de-Feria.png')
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/'pack.zip','w',zipfile.ZIP_DEFLATED) as z:
 assert not set(old.namelist())&set(adds)
 for n in old.namelist():z.writestr(n,old.read(n))
 for n,b in adds.items():z.writestr(n,b)
h=hashlib.sha1((R/'pack.zip').read_bytes()).hexdigest()
name='NekoMC-Furniture-Paseo-Feria-'+h[:12]+'.zip'
(R/'pack.zip').replace(R/name)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/name) as new:
 assert not new.testzip()
 assert all(old.read(n)==new.read(n) for n in old.namelist())
 assert all(json.loads(new.read(V))['variants'][k]==vanilla['variants'][k] for k in ('type=top','type=bottom'))
 assert set(new.namelist())-set(old.namelist())==set(adds)
(R/'hashes.json').write_bytes(js({'oldSha1':OLD,'sha1':h,'sha256':hashlib.sha256((R/name).read_bytes()).hexdigest(),'packName':name}))
print('PASS: native single slabs unchanged; all prior pack entries unchanged. '+name)
