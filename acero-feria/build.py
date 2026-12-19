
from pathlib import Path
import os,json,hashlib,zipfile,io,random,math,gzip,zlib
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent; D=Path.home()/'Downloads'; MC=D/'NekoMC-Paper'
old_meta=json.loads((D/'NekoMC-Marmol-Eclipse-Update'/'hashes.json').read_text())
base=D/'NekoMC-Marmol-Eclipse-Update'/old_meta['packName']
KAIRO='aa2427d5256522e49e8152587fea732ea5a882da'
assert hashlib.sha1(base.read_bytes()).hexdigest()==old_meta['sha1']
game=Path(os.environ['APPDATA'])/'.minecraft/versions/26.4/26.4.jar'
families=[
 ['resin_bricks','resin_brick_stairs','resin_brick_slab'],
 ['chiseled_resin_bricks','red_nether_brick_stairs','red_nether_brick_slab'],
 ['red_nether_bricks','red_nether_brick_stairs','red_nether_brick_slab'],
 ['polished_andesite','polished_andesite_stairs','polished_andesite_slab'],
 ['end_stone_bricks','end_stone_brick_stairs','end_stone_brick_slab'],
 ['waxed_cut_copper','waxed_cut_copper_stairs','waxed_cut_copper_slab'],
 ['polished_granite','polished_granite_stairs','polished_granite_slab'],
 ['purpur_block','purpur_stairs','purpur_slab'],
 ['polished_blackstone_bricks','polished_blackstone_brick_stairs','polished_blackstone_brick_slab'],
 ['mud_bricks','mud_brick_stairs','mud_brick_slab'],
 ['smooth_red_sandstone','smooth_red_sandstone_stairs','smooth_red_sandstone_slab'],
 ['cut_red_sandstone','cut_red_sandstone_stairs','cut_red_sandstone_slab'],
]
fences=['crimson_fence','warped_fence','pale_oak_fence','acacia_fence','mangrove_fence','dark_oak_fence','bamboo_fence','nether_brick_fence','jungle_fence']
def state(c):return f'assets/minecraft/blockstates/{c}.json'
def item(c):return f'assets/minecraft/items/{c}.json'
with zipfile.ZipFile(base) as old,zipfile.ZipFile(game) as v:
 reserved=set(old.namelist()); vanilla=set(v.namelist())
 unused={c:('minecraft:'+c).encode() for c in set(fences+sum(families,[])) if state(c) not in reserved and item(c) not in reserved and state(c) in vanilla and item(c) in vanilla}
regions=sorted(p for w in MC.glob('world*') if w.is_dir() for p in w.rglob('*.mca') if p.parent.name=='region')
assert regions,'No world regions'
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
    # Prefix length keeps e.g. polished_andesite distinct from polished_andesite_stairs.
    if len(n).to_bytes(2,'big')+n in data: del unused[c]
   checked+=1
print(f'Unused after {checked} saved chunks:',sorted(unused),flush=True)
def pick(lst):
 for i in lst:
  if i in unused:return i
 raise ValueError(f'No unused carrier: {lst}')
family=next((xs for xs in families if all(c in unused for c in xs)),None)
if family is None:family=[pick([xs[i] for xs in families]) for i in range(3)]
full,stairs,slab=family; fence=pick(fences)
print('Selected carriers:',full,stairs,slab,fence,flush=True)
N=32
def dye(color,delta):return tuple(max(0,min(255,round(v+delta))) for v in color)
def brushed(color,k,vert=False):
 im=Image.new('RGB',(N,N)); rr=random.Random(k)
 scratches=[rr.uniform(-4,4) for _ in range(N)]
 for y in range(N):
  for x in range(N):
   a,b=(y,x) if vert else (x,y)
   delta=3*math.sin(2*math.pi*(a+1.5*b)/N)+scratches[b]+rr.uniform(-2.2,2.2)
   im.putpixel((x,y),dye(color,delta))
 return im
def rivet(d,x,y):
 d.line((x-1,y,x+1,y),fill='#56616c');d.point((x,y+1),fill='#3a4651')
 d.point((x,y-1),fill='#dfded6');d.point((x,y),fill='#adb5b9')
top=brushed((121,133,145),18);dt=ImageDraw.Draw(top)
dt.rectangle((0,0,31,31),outline='#3f4a54',width=1)
dt.line((1,1,30,1),fill='#b0bac0');dt.line((1,1,1,30),fill='#929da5')
dt.line((2,30,30,30),fill='#64727a')
for x in (4,27):
 for y in (4,27):rivet(dt,x,y)
# sparse embossed slip-resistant ribs in the tread, away from the border.
for x,y in [(10,10),(19,10),(14,15),(23,15),(9,20),(18,20)]:
 dt.line((x,y+2,x+3,y-1),fill='#56656f',width=1)
 dt.line((x+1,y+2,x+4,y-1),fill='#aab4bb',width=1)
side=brushed((80,91,103),19);ds=ImageDraw.Draw(side)
for y in (0,16):
 ds.line((0,y,31,y),fill='#bec3c3')
 ds.line((0,y+1,31,y+1),fill='#404d58')
 ds.line((1,y+3,30,y+3),fill='#904337')
 ds.line((1,y+4,30,y+4),fill='#ba5346')
 ds.line((1,y+5,30,y+5),fill='#743a36')
 ds.line((0,y+14,31,y+14),fill='#646f79')
 ds.line((0,y+15,31,y+15),fill='#303b46')
 for x in (3,28):rivet(ds,x,y+10)
bottom=brushed((66,77,87),24);db=ImageDraw.Draw(bottom);db.rectangle((0,0,31,31),outline='#343f47')
post=brushed((111,124,134),25,True);dp=ImageDraw.Draw(post)
for x,col in [(12,'#515965'),(13,'#c7c7c1'),(19,'#58616c')]:dp.line((x,0,x,31),fill=col)
for y,col in [(0,'#e1d4b8'),(1,'#eee0c2'),(2,'#aa4b41'),(3,'#b45448'),(4,'#653631'),(7,'#3f4952'),(28,'#515d68'),(30,'#79858e'),(31,'#454e58')]:
 dp.line((12,y,19,y),fill=col)
rail=brushed((131,143,148),88);dr=ImageDraw.Draw(rail)
for y in (2,14):
 dr.line((0,y,18,y),fill='#a94b40')
 dr.line((0,y+1,18,y+1),fill='#d0705f')
 dr.line((0,y+2,18,y+2),fill='#8b4036')
 dr.line((0,y+4,18,y+4),fill='#c0b9a1')
 dr.line((0,y+5,18,y+5),fill='#52606b')
for x in (3,14):
 for y in (5,17):rivet(dr,x,y)
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def js(data):return (json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
def asset(group,name,ext):return f'assets/nekomc/{group}/block/acero_feria_{name}.{ext}'
def tex(name): return 'nekomc:block/acero_feria_'+name
def model(name,parent,textures):
 data={'parent':'minecraft:block/'+parent,'textures':{k:tex(v) for k,v in textures.items()}}
 additions[asset('models',name,'json')]=js(data);return tex(name)
additions={asset('textures',n,'png'):png(im) for n,im in [('piso',top),('chapa',side),('bajo',bottom),('poste',post),('travesano',rail)]}
common={'bottom':'bajo','top':'piso','side':'chapa'}
cube=model('bloque','cube_bottom_top',common)
st=model('escalera','stairs',common);inner=model('escalera_interior','inner_stairs',common);outer=model('escalera_exterior','outer_stairs',common)
sl=model('losa','slab',common); su=model('losa_alta','slab_top',common)
fp=model('valla_poste','fence_post',{'texture':'poste'});fs=model('valla_travesano','fence_side',{'texture':'travesano'})
fi=model('valla_item','fence_inventory',{'texture':'travesano'})
mapping={
 full:{'':'bloque'}, stairs:{'straight':'escalera','inner_left':'escalera_interior','inner_right':'escalera_interior','outer_left':'escalera_exterior','outer_right':'escalera_exterior'},
 slab:{'type=bottom':'losa','type=double':'bloque','type=top':'losa_alta'}
}
choices=[(full,'bloque','Bloque de acero de feria'),(stairs,'escalera','Escalera de acero de feria'),(slab,'losa','Losa de acero de feria'),(fence,'valla_item','Valla de acero de feria')]
langs={}
with zipfile.ZipFile(game) as v:
 for material,n,label in choices:
  texture_state=json.loads(v.read(state(material)))
  if material==fence:
   for idx,part in enumerate(texture_state['multipart']):
    part['apply']['model']=fp if idx==0 else fs
   assert len(texture_state['multipart'])==5
  else:
   if material==stairs:assert len(texture_state['variants'])==40
   for k,entry in texture_state['variants'].items():
    name=mapping[material][k.split('shape=')[-1] if material==stairs else k]
    # Some vanilla full blocks use an array of randomly rotated models.
    for e in entry if isinstance(entry,list) else [entry]:e['model']=tex(name)
  additions[state(material)]=js(texture_state)
  additions[item(material)]=js({'model':{'type':'minecraft:model','model':tex(n)}})
  langs['block.minecraft.'+material]=label
 for locale in ('es_es','es_mx','en_us'):
  p='assets/minecraft/lang/'+locale+'.json'
  translation=langs if locale.startswith('es_') else {'block.minecraft.'+b:'Fairground steel '+v for (b,_,_),v in zip(choices,['block','stairs','slab','fence'])}
  if p in reserved:
   with zipfile.ZipFile(base) as prev:prior=json.loads(prev.read(p))
   assert not set(prior)&set(translation),'Existing language keys overlap'
   prior.update(translation);translation=prior
  additions[p]=js(translation)
assert set(reserved)&set(additions)<= {f'assets/minecraft/lang/{loc}.json' for loc in ('es_es','es_mx','en_us')}
def render_sheet():
 sheet=Image.new('RGB',(1200,595),'#121416'); d=ImageDraw.Draw(sheet)
 font=lambda s,b=False:ImageFont.truetype(r'C:\Windows\Fonts\segoeui'+('b' if b else '')+'.ttf',s)
 d.text((44,26),'NEKOMC  /  PASEO DE FERIA',fill='#db8771',font=font(18,True))
 d.text((42,53),'Acero de Feria',fill='#ece7db',font=font(56,True))
 d.text((46,131),'Chapa remachada, acero satinado y esmalte rojo de caseta.',fill='#afb4b8',font=font(21))
 def texture(quad,im,shade=1):
  from PIL import ImageEnhance
  pts=[(float(x),float(y)) for x,y in quad]
  w,h=im.size
  M=[]
  for (x,y),(u,v) in zip(pts,[(0.,0.),(w,0.),(w,h),(0.,h)]):
   M += [[x,y,1.,0.,0.,0.,-x*u,-y*u,u],[0.,0.,0.,x,y,1.,-x*v,-y*v,v]]
  for i in range(8):
   j=max(range(i,8),key=lambda j:abs(M[j][i])); M[j],M[i]=M[i],M[j]
   piv=M[i][i];M[i]=[z/piv for z in M[i]]
   for j in range(8):
    if i!=j:
     f=M[j][i];M[j]=[a-f*b for a,b in zip(M[j],M[i])]
  warp=ImageEnhance.Brightness(im).enhance(shade).transform(sheet.size,Image.Transform.PERSPECTIVE,tuple(p[-1] for p in M),Image.Resampling.NEAREST)
  mask=Image.new('L',sheet.size);ImageDraw.Draw(mask).polygon(quad,fill=255)
  sheet.paste(warp,(0,0),mask)
 def box(ox,oy,shape,mats=(top,side,side)):
  x0,y0,z0,x1,y1,z1=shape
  P=lambda x,y,z:(round(ox+(x-z)*82),round(oy+(x+z)*46-y*100))
  s=mats[1];r=mats[2];t=mats[0]
  if s is side:s=side.crop((round(x0*32),round((1-y1)*32),round(x1*32),round((1-y0)*32)))
  if r is side:r=side.crop((round(z0*32),round((1-y1)*32),round(z1*32),round((1-y0)*32)))
  texture([P(x0,y1,z1),P(x1,y1,z1),P(x1,y0,z1),P(x0,y0,z1)],s,.83)
  texture([P(x1,y1,z1),P(x1,y1,z0),P(x1,y0,z0),P(x1,y0,z1)],r,.69)
  texture([P(x0,y1,z0),P(x1,y1,z0),P(x1,y1,z1),P(x0,y1,z1)],t)
 for j,label in enumerate(('Bloque','Escalera','Losa','Valla')):
  x=45+j*282
  d.rounded_rectangle((x,190,x+263,506),radius=13,fill='#1c2024',outline='#3b4349',width=1)
  d.text((x+17,458),label,fill='#eee6d4',font=font(22,True))
 ox,oy=173,328
 box(ox,oy,(0,0,0,1,1,1))
 ox=454
 box(ox,oy,(0,0,0,1,.5,1))
 box(ox,oy,(0,.5,0,1,1,.5))
 box(737,oy,(0,0,0,1,.5,1))
 ox=1008
 box(ox,oy,(.375,0,.375,.625,1,.625),(post.crop((12,12,20,20)),post.crop((12,0,20,32)),post.crop((12,0,20,32))))
 for z in (.38,.76):
  box(ox,oy,(.437,z,.58,.563,z+.185,1.3),(rail.crop((14,0,18,18)),rail.crop((14,2,18,8)),rail.crop((0,2,18,8))))
 d.text((47,542),'Cuatro bloques de construcción · muestra de materiales, no captura del juego',fill='#8f9ca4',font=font(16))
 sheet.save(R/'Vista-Acero-de-Feria.png')
render_sheet()
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/'output.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in old.namelist():
  if n not in additions:z.writestr(n,old.read(n))
 for n,b in additions.items():z.writestr(n,b)
h=hashlib.sha1((R/'output.zip').read_bytes()).hexdigest()
name='NekoMC-Furniture-Acero-Feria-'+h[:12]+'.zip'; (R/'output.zip').replace(R/name)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(R/name) as new:
 assert not new.testzip()
 assert all(old.read(n)==new.read(n) for n in old.namelist() if n not in additions)
 for path in set(old.namelist())&set(additions):
  original=json.loads(old.read(path));added=json.loads(new.read(path))
  assert all(added[k]==v for k,v in original.items())
(R/'hashes.json').write_bytes(js({'oldSha1':old_meta['sha1'],'compatible':[old_meta['sha1'],KAIRO],'sha1':h,'sha256':hashlib.sha256((R/name).read_bytes()).hexdigest(),'packName':name,'blocks':{'bloque':full,'escalera':stairs,'losa':slab,'valla':fence}}))
print('PASS: cumulative pack, all stair states, slab states and four fence connections retained.',name)

