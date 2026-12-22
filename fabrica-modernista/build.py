from pathlib import Path
import os,json,zipfile,hashlib,io,zlib,gzip,math,random,sys,re
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent; D=Path.home()/'Downloads'; MC=D/'NekoMC-Paper'
BASE=D/'NekoMC-Base-01'/'NekoMC-Furniture-Seto-Podado-c5a714168521.zip'
VAN=Path(os.environ['APPDATA'])/'.minecraft/versions/26.4/26.4.jar'
OLD='c5a714168521edaabc6423a3e18a6c4963912663'
# Full solid block carriers reserved only after checking saved chunks and pack conflicts.
Z=[
 ('Entrada',[('Terrazo Perla','chiseled_cinnabar','terrazzo',(188,191,188),(83,96,98)),('Panel Roble Claro','cinnabar_bricks','slats',(159,120,75),(87,63,43)),('Plafon Blanco Mate','polished_cinnabar','ceiling',(214,219,218),(150,162,165))]),
 ('Fichaje',[('Gres Azul Pizarra','chiseled_sulfur','tile',(88,111,125),(48,71,87)),('Panel Acero Azul','sulfur_bricks','panel',(119,144,157),(47,75,92)),('Plafon Lineal','polished_sulfur','linear',(197,206,211),(116,133,145))]),
 ('Seguridad',[('Epoxi Grafito','chiseled_soulshale','epoxy',(63,72,77),(81,94,101)),('Panel Antracita','chiseled_resin_bricks','panel',(53,66,73),(132,155,163)),('Techo Tecnico Grafito','chiseled_red_sandstone','perforated',(87,102,109),(39,49,54))]),
 ('Lavabos',[('Porcelanico Antideslizante','smooth_red_sandstone','tile',(126,145,145),(78,98,101)),('Azulejo Marfil','chiseled_quartz_block','subway',(223,229,224),(163,180,177)),('Techo Higienico','quartz_bricks','ceiling',(227,231,228),(183,199,196))]),
 ('Vestuarios',[('Goma Verde Salvia','smooth_quartz','rubber',(101,139,125),(63,100,89)),('Panel Verde Salvia','magenta_concrete','panel',(149,175,161),(78,114,106)),('Plafon Arena','pink_concrete','linear',(208,204,182),(142,145,125))]),
 ('Produccion',[('Epoxi Industrial Azul','lime_concrete','epoxy',(66,99,124),(99,132,147)),('Panel Sandwich Blanco','orange_concrete','ribbed',(190,202,198),(103,126,133)),('Chapa Industrial','cyan_concrete','ribbed',(114,134,144),(62,84,98))]),
 ('Almacenaje',[('Hormigon Cuarzo','green_concrete','concrete',(137,141,136),(84,91,92)),('Chapa Galvanizada','purple_concrete','ribbed',(146,161,166),(71,91,102)),('Techo Nave Almacen','brown_concrete','beam',(87,105,117),(42,61,73))])
]
rows=[(z,*m) for z,ms in Z for m in ms]
carriers=[m[2] for m in rows]
assert len(carriers)==len(set(carriers))==21
def check_world():
 found=set();count=0
 folders=[p for w in MC.glob('world*') if w.is_dir() for p in w.rglob('*.mca') if p.parent.name=='region'];assert folders
 names={('minecraft:'+n).encode():n for n in carriers}
 pat=re.compile(b'|'.join(re.escape(len(k).to_bytes(2,'big')+k) for k in names))
 for p in folders:
  with p.open('rb') as f:
   h=f.read(4096);assert len(h)==4096
   for i in range(1024):
    off=int.from_bytes(h[4*i:4*i+3],'big')
    if not off:continue
    f.seek(off*4096);ln=int.from_bytes(f.read(4),'big');t=int.from_bytes(f.read(1),'big')
    if t&128:
     pp=p.stem.split('.');xx=int(pp[1])*32+i%32;zz=int(pp[2])*32+i//32
     packed=p.with_name(f'c.{xx}.{zz}.mcc').read_bytes();t&=127
    else:
     assert 1<ln<=h[4*i+3]*4096-4,(p,i,ln)
     packed=f.read(ln-1)
    if t==2:data=zlib.decompress(packed)
    elif t==1:data=gzip.decompress(packed)
    elif t==3:data=packed
    else:raise ValueError((p,t))
    assert data[:1]==b'\x0a'
    for m in pat.finditer(data):found.add(names[m.group()[2:]])
    count+=1
 if found:raise ValueError('Carriers already present: '+', '.join(sorted(found)))
 print('PASS: 21 carriers absent in',count,'saved chunks across',len(folders),'region files',flush=True)
 return count
if '--check-world' in sys.argv:check_world();sys.exit()
assert hashlib.sha1(BASE.read_bytes()).hexdigest()==OLD
count=check_world()
N=64
def clamp(x):return max(0,min(255,round(x)))
def adjust(col,shade):return tuple(clamp(c+shade) for c in col)
def mix(a,b,t):return tuple(clamp(x*(1-t)+y*t) for x,y in zip(a,b))
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def js(obj):return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
def make(kind,base,accent,seed):
 r=random.Random(seed);im=Image.new('RGB',(N,N));pix=im.load()
 for y in range(N):
  for x in range(N):
   # Periodic noise avoids seams across adjacent blocks.
   w=math.cos(x*math.tau/16+y*math.tau/64)+math.sin(y*math.tau/8-x*math.tau/32)
   d=r.gauss(0,1.8)+w*1.6
   c=adjust(base,d)
   if kind=='terrazzo':
    if r.random()<.085:c=mix(base,accent,r.uniform(.22,.62))
    if x==0 or y==0:c=adjust(base,-28)
    elif x==1 or y==1:c=adjust(base,7)
   elif kind=='slats':
    q=x%8
    if q==0:c=adjust(base,-41)
    elif q==1:c=adjust(base,13)
    else:c=adjust(base,d+4*math.sin(y*math.tau/64+x*1.3)+2*math.cos(y*math.tau/16+x))
   elif kind=='ceiling':
    a=x%32;b=y%32
    if a==0 or b==0:c=adjust(accent,-8)
    elif a==1 or b==1:c=adjust(base,9)
   elif kind=='linear':
    q=x%32
    if q==0 or y==0:c=adjust(accent,-9)
    elif q==1 or y==1:c=adjust(base,12)
    elif q in (14,15,16,17):c=adjust(base,12)
    elif q in (13,18):c=adjust(accent,12)
   elif kind=='panel':
    if x==0 or y==0:c=adjust(accent,-12)
    elif x==1 or y==1:c=adjust(base,15)
    elif y in (58,59):c=accent
    elif y==60:c=adjust(base,12)
    elif x in (4,59) and y in (4,55):c=adjust(accent,-23)
   elif kind=='perforated':
    if x==0 or y==0:c=adjust(base,-25)
    elif (x%5,y%5) in ((2,2),(2,3),(3,2),(3,3)) and x<61 and y<61:c=accent
   elif kind=='tile':
    if x%32==0 or y%32==0:c=accent
    elif x%32==1 or y%32==1:c=adjust(base,8)
    else:c=adjust(base,d+2*math.cos(x*math.tau/16)*math.sin(y*math.tau/16))
   elif kind=='subway':
    off=16*((y//16)%2);q=(x+off)%32;t=y%16
    if q==0 or t==0:c=accent
    elif q==1 or t==1:c=adjust(base,8)
   elif kind=='rubber':
    if x==0 or y==0:c=adjust(base,-22)
    elif (x%8-4)**2+(y%8-4)**2<6:c=adjust(base,9 if x%8<4 or y%8<4 else -12)
   elif kind=='epoxy':
    if (x+y)%11==0 and r.random()<.65:c=mix(base,accent,.4)
    if x==0 or y==0:c=adjust(base,-8)
   elif kind=='concrete':
    c=adjust(base,d+r.gauss(0,2.4)+3*math.sin(x*math.tau/32)*math.sin(y*math.tau/32))
    if x==0 or y==0:c=adjust(base,-17)
   elif kind=='ribbed':
    q=x%16
    if q in (0,15):c=adjust(accent,-8)
    elif q in (1,14):c=adjust(base,15)
    elif q in (2,13):c=adjust(base,6)
    else:c=adjust(base,d+(5-q/2))
    if (x%16,y%32) in ((5,4),(10,4)):c=adjust(accent,-17)
   elif kind=='beam':
    q=x%32
    if q<4 or q>=29:c=adjust(accent,-4)
    elif q in (4,28):c=adjust(base,17)
    else:c=adjust(base,d+4*math.cos(x*math.tau/32))
    if y in (0,63):c=adjust(c,-12)
   pix[x,y]=c
 return im
assets={}; pics=[]; mapping=[]
with zipfile.ZipFile(BASE) as old,zipfile.ZipFile(VAN) as vanilla:
 reserved=set(old.namelist()); vnames=set(vanilla.namelist())
 for i,(zone,label,carrier,kind,bg,fg) in enumerate(rows):
  key=f'fabrica_{i+1:02d}';tex=f'nekomc:block/{key}'
  state=f'assets/minecraft/blockstates/{carrier}.json';item=f'assets/minecraft/items/{carrier}.json'
  assert state not in reserved and item not in reserved and state in vnames and item in vnames
  assert set(json.loads(vanilla.read(state))['variants'])=={''}
  # All faces opaque and native full cube. No animation or entities.
  im=make(kind,bg,fg,9200+i);pics.append(im)
  assets[f'assets/nekomc/textures/block/{key}.png']=png(im)
  assets[f'assets/nekomc/models/block/{key}.json']=js({'parent':'minecraft:block/cube_all','textures':{'all':tex}})
  assets[state]=js({'variants':{'':{'model':tex}}})
  assets[item]=js({'model':{'type':'minecraft:model','model':tex}})
  mapping.append({'zona':zone,'uso':['Suelo','Pared','Techo'][i%3],'nombre':label,'bloque':'minecraft:'+carrier})
 for locale in ['es_es','es_mx','en_us']:
  p='assets/minecraft/lang/'+locale+'.json'; prior=json.loads(old.read(p)) if p in reserved else {}
  for (_,label,carrier,*_) in rows:
   k='block.minecraft.'+carrier;assert k not in prior
   prior[k]='NekoMC | '+label
  assets[p]=js(prior)
 collisions=set(reserved)&set(assets);assert collisions<={'assets/minecraft/lang/'+l+'.json' for l in ['es_es','es_mx','en_us']}
 with zipfile.ZipFile(R/'output.zip','w',zipfile.ZIP_DEFLATED) as out:
  for name in old.namelist():
   if name not in assets:out.writestr(name,old.read(name))
  for name,data in assets.items():out.writestr(name,data)
sha1=hashlib.sha1((R/'output.zip').read_bytes()).hexdigest()
name='NekoMC-Furniture-Fabrica-'+sha1[:12]+'.zip'; (R/'output.zip').replace(R/name)
with zipfile.ZipFile(BASE) as old,zipfile.ZipFile(R/name) as new:
 assert not new.testzip() and len(new.namelist())==len(set(new.namelist()))
 assert all(old.read(k)==new.read(k) for k in old.namelist() if k not in collisions)
 for k in collisions:
  prior=json.loads(old.read(k));now=json.loads(new.read(k));assert all(now[x]==v for x,v in prior.items())
 for i,rec in enumerate(mapping):
  k=f'fabrica_{i+1:02d}';c=rec['bloque'].split(':')[1];assert json.loads(new.read(f'assets/minecraft/blockstates/{c}.json'))['variants']['']['model']==f'nekomc:block/{k}'
  assert Image.open(io.BytesIO(new.read(f'assets/nekomc/textures/block/{k}.png'))).size==(64,64)
assert len({im.tobytes() for im in pics})==21
(R/'hashes.json').write_bytes(js({'oldSha1':OLD,'sha1':sha1,'sha256':hashlib.sha256((R/name).read_bytes()).hexdigest(),'packName':name,'mapping':mapping,'chunks':count}))
sheet=Image.new('RGB',(1220,1450),'#111b22');draw=ImageDraw.Draw(sheet)
font=lambda s,b=False:ImageFont.truetype(r'C:\Windows\Fonts\segoeui'+('b' if b else '')+'.ttf',s)
draw.text((36,22),'NEKOMC / INDUSTRIAL SERIES 01',font=font(19,True),fill='#8dd4cd')
draw.text((34,49),'Factory Modernist',font=font(41,True),fill='#f0f3f1')
draw.text((35,104),'21 materiales · 7 ambientes · texturas de bloques 64 x 64',font=font(19),fill='#aebec4')
for c,t in enumerate(('SUELO','PARED','TECHO')):draw.text((220+c*326,147),t,font=font(19,True),fill='#8dd4cd')
for i,(zone,label,carrier,*_) in enumerate(rows):
 col=i%3;row=i//3;y=180+row*179;x=220+col*326
 if col==0:
  draw.text((34,y+33),zone,font=font(23,True),fill='#f0f3f1')
  draw.line((35,y+169,1177,y+169),fill='#2d404a')
 tile=Image.new('RGB',(128,64))
 for tx in range(2):tile.paste(pics[i],(tx*64,0))
 sheet.paste(tile.resize((286,143),Image.Resampling.NEAREST),(x,y))
 draw.text((x,y+145),label,font=font(17,True),fill='#edf2f1')
sheet.save(R/'Vista-Fabrica.png')
doc=['# NekoMC - Factory Modernist','', '21 bloques nativos decorativos: 7 zonas x suelo/pared/techo. Un solo pack acumulativo; no requiere plugin ni entidades nuevas. Los techos no emiten luz real. Coloca luces por separado.','', 'Los materiales reutilizan 21 IDs vanilla sin presencia en los chunks guardados analizados. Evita usar esos IDs buscando su antiguo aspecto vanilla. El instalador comprueba de nuevo los chunks con Paper parado antes de cambiar el pack.','', '## WorldEdit','', '| Zona | Uso | Material | Comando |','|---|---|---|---|']
for m in mapping:doc.append(f"| {m['zona']} | {m['uso']} | {m['nombre']} | `//set {m['bloque']}` |")
doc+=['','Selecciona dos esquinas con //wand, usa el comando correspondiente y //undo para deshacer. Prueba primero 2 x 2.','','Siguiente fase: palets, cajas y carretilla elevadora, no incluidos.']
(R/'LEEME.md').write_text('\n'.join(doc)+'\n',encoding='utf-8')
print('PASS: 21 unique textures and native states; preserved',len(old.namelist()) if False else 'all previous assets',name,flush=True)

