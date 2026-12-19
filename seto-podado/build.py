from pathlib import Path
import math,random,json,hashlib,zipfile,io,subprocess,re
from PIL import Image,ImageDraw
D=Path.home()/'Downloads'; R=Path(__file__).parent
live=D/'NekoMC-Paper/plugins/NekoMCCatalog.jar'
K=D/'NekoMC-Kairo-RS-Update'
base=D/'NekoMC-Galaxy-Update/NekoMC-Furniture-Firmamento-Galaxy-71e2f62862da.zip'
id='bot_seto_muro'
def sha(p,h='sha256'): return hashlib.new(h,p.read_bytes()).hexdigest()
old=sha(live); assert old==sha(K/'NekoMCCatalog.jar')
assert sha(base,'sha1')=='71e2f62862da0795d8a472f923f91b067099002d'
source=(K/'Furniture.java').read_text(encoding='utf-8')
for oldline,newline in [
 ('Map.entry("bot_boj_seto",PlantGroup.JARDIN),','Map.entry("bot_seto_muro",PlantGroup.JARDIN),'),
 ('case "bot_boj_seto" -> new PlantSize(1.000000f,0.950000f,1.062500f);','case "bot_seto_muro" -> new PlantSize(1f,1f,2f);')]:
 assert source.count(oldline)==1
 source=source.replace(oldline,oldline+'\n        '+newline,1)
(R/'Furniture.java').write_text(source,encoding='utf-8')
args=(K/'javac.args').read_text(encoding='utf-8-sig')
args=args.split('-d classes')[0]
# Existing javac classpath is absolute and uses the exact server dependencies.
assert '-classpath' in args
(R/'javac.args').write_text(args+'-d classes\nFurniture.java\n',encoding='utf-8')
(R/'classes').mkdir(exist_ok=True)
subprocess.run([r'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot\bin\javac.exe','@javac.args'],cwd=R,check=True)
rng=random.Random(8267)
tex=Image.new('RGB',(64,128)); pix=tex.load()
for y in range(128):
 for x in range(64):
  v=3*math.sin(math.tau*x/64*3+math.sin(y*.14))+4*math.cos(math.tau*x/64*6-y*.12)+rng.randint(-5,5)
  pix[x,y]=(round(25+v),round(56+v),round(28+v))
for j in range(2300):
 x,y=rng.randrange(64),rng.randrange(128)
 w,h=rng.choice(((2,2),(3,2),(4,2),(2,3),(3,4)))
 v=rng.randint(-9,18); t=5*math.sin(x*.29-y*.17)
 c=(round(36+v+t),round(78+v*1.6+t),round(35+v*.58))
 for a in range(w):
  for b in range(h):
   if (w>2 or h>2) and a in (0,w-1) and b in (0,h-1): continue
   yy=(y+b)%128; xx=(x+a)%64
   z=(5,8,2) if b==0 else (0,0,0)
   pix[xx,yy]=tuple(c[k]+z[k] for k in range(3))
b=io.BytesIO(); tex.save(b,format='PNG'); png=b.getvalue()
# Contiguous tiers soften the front and back edges at crown; lateral faces align in a row.
bands=[(0,1.5,1.65),(1.5,3.0,.9),(3,28,.25),(28,29.8,.65),(29.8,31.1,1.35),(31.1,32,2.4)]
els=[]
for i,(y,Y,z) in enumerate(bands):
 faces={f:{'texture':'#leaf','uv':[0,round(16-Y/2,4),16,round(16-y/2,4)]} for f in ('north','south','east','west')}
 for f in ('up','down'):
  faces[f]={'texture':'#leaf','uv':[0,1,16,9]}
 els.append({'from':[0,y,z],'to':[16,Y,16-z],'faces':faces})
model={'textures':{'leaf':'nekomc:block/botanica/seto_muro','particle':'nekomc:block/botanica/seto_muro'},'elements':els,'display':{'gui':{'rotation':[14,30,0],'scale':[.42]*3,'translation':[0,-3.3,0]},'ground':{'scale':[.28]*3},'firstperson_righthand':{'scale':[.35]*3},'thirdperson_righthand':{'scale':[.3]*3}}}
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
add={'assets/nekomc/textures/block/botanica/seto_muro.png':png,'assets/nekomc/models/block/botanica/'+id+'.json':js(model),'assets/nekomc/items/furniture/'+id+'.json':js({'model':{'type':'minecraft:model','model':'nekomc:block/botanica/'+id}})}
temp=R/'pack.zip'
with zipfile.ZipFile(base) as a,zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as out:
 assert set(a.namelist()).isdisjoint(add)
 for n in a.namelist():out.writestr(n,a.read(n))
 for n,v in add.items():out.writestr(n,v)
h=sha(temp,'sha1'); pack=R/('NekoMC-Furniture-Seto-Podado-'+h[:12]+'.zip');temp.replace(pack)
new=R/'NekoMCCatalog.jar'
row='\t'.join([id,'Seto podado de boj','Botánica / JARDIN','floor','0','0','0','16','32','16','0','0']).encode()
with zipfile.ZipFile(live) as a,zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as out:
 for n in a.namelist():
  if re.fullmatch(r'nekomc/furniture/Furniture[^/]*\.class',n):continue
  v=a.read(n)
  if n=='catalog.tsv':assert id.encode() not in v;v=v.rstrip(b'\r\n')+b'\n'+row+b'\n'
  if n=='collision.tsv':v=v.rstrip(b'\r\n')+b'\n'+id.encode()+b'\tinteraction\t\n'
  if n=='plugin.yml':v=v.replace(b"version: '3.0-beta8'",b"version: '3.0-beta9'")
  out.writestr(n,v)
 for p in (R/'classes/nekomc/furniture').glob('Furniture*.class'):out.write(p,p.relative_to(R/'classes').as_posix())
with zipfile.ZipFile(live) as a,zipfile.ZipFile(new) as b,zipfile.ZipFile(base) as c,zipfile.ZipFile(pack) as d:
 assert not b.testzip() and not d.testzip()
 assert set(a.namelist())<=set(b.namelist())
 assert all(a.read(n)==b.read(n) for n in a.namelist() if n not in ('catalog.tsv','collision.tsv','plugin.yml') and not re.fullmatch(r'nekomc/furniture/Furniture[^/]*\.class',n))
 assert all(c.read(n)==d.read(n) for n in c.namelist())
 assert sum(1 for l in b.read('catalog.tsv').splitlines() if l.startswith(id.encode()+b'\t'))==1
 assert min(e['from'][1] for e in els)==0 and max(e['to'][1] for e in els)==32
 assert all(e['from'][0]==0 and e['to'][0]==16 for e in els)
 assert all(a['to'][1]==b['from'][1] for a,b in zip(els,els[1:]))
manifest=dict(packName=pack.name,pack=sha(pack),sha1=h,jar=sha(new),oldJar=old,oldSha1=sha(base,'sha1'),publicPath='seto-podado/'+pack.name)
(R/'hashes.json').write_bytes(js(manifest))
print('PASS: catalog JAR, old entries, resource pack, 1x2 geometry, continuous sides',pack.name)
