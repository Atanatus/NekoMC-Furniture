"""CEL EVERYDAY v35: original item illustrations; no native pixel reuse."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,copy,hashlib,io,json,math,zipfile,collections
P='assets/minecraft/'
NAMES='lead saddle bucket water_bucket milk_bucket flint_and_steel glass_bottle experience_bottle fermented_spider_eye blaze_powder glistering_melon_slice slime_ball string'.split()
class Icon:
 def __init__(self):self.im=Image.new('RGBA',(64,64));self.d=ImageDraw.Draw(self.im)
 def poly(self,p,c,o=None,w=1):
  p=[(round(x),round(y)) for x,y in p];self.d.polygon(p,fill=c)
  if o:self.d.line(p+[p[0]],fill=o,width=w,joint='curve')
 def line(self,p,c,w):self.d.line(p,fill=c,width=w,joint='curve')
 def ellipse(self,b,c,o=None,w=1):self.d.ellipse(b,fill=c,outline=o,width=w)
 def curve(self,pts,c,w):
  # Cubic Bézier curves sampled on original coordinates; rounded joints via circles.
  q=[]
  for j in range(0,len(pts)-1,3):
   a,b,d,e=pts[j:j+4]
   for k in range(31):
    t=k/30;s=1-t;q.append((round(s**3*a[0]+3*s*s*t*b[0]+3*s*t*t*d[0]+t**3*e[0]),round(s**3*a[1]+3*s*s*t*b[1]+3*s*t*t*d[1]+t**3*e[1])))
  self.line(q,c,w)
  r=w//2
  for x,y in (q[0],q[-1]):self.ellipse((x-r,y-r,x+r,y+r),c)
 def end(self):return self.im

def rope(n):
 i=Icon();lead=n=='lead';o,s,b,h=('#4d3830','#8c633e','#c59661','#eac899') if lead else ('#61717a','#a7b3b0','#e1e3d4','#fff9e9')
 path=[(45,50),(20,57),(8,46),(12,29),(15,12),(34,6),(44,14),(57,25),(48,42),(32,40),(20,38),(20,26),(30,24),(36,22),(40,28),(39,34)]
 for cc,w in ((o,9),(s,6),(b,4)):i.curve(path,cc,w)
 i.curve([(14,32),(13,19),(31,8),(42,15)],h,2);i.curve([(23,31),(23,25),(30,23),(34,25)],h,2)
 tail=[(34,40),(44,44),(52,37),(50,26),(49,20),(46,14),(54,8)] if lead else [(34,40),(45,39),(53,44),(53,51),(52,56),(58,58),(58,52)]
 # Avoid detached rope: tip is joined via the visible crossing.
 for cc,w in ((o,7),(s,5),(b,3)):i.curve(tail,cc,w)
 if lead:
  i.poly([(50,6),(56,4),(60,9),(58,15),(52,17),(48,12)],'#344653',o,2)
  i.poly([(52,8),(56,7),(57,10),(55,13),(52,13)],'#e3b985')
  i.line([(52,7),(56,6)],'#e5e3cb',2)
 else:
  i.line([(50,49),(53,51),(54,55)],h,2)
 # Two selective twist marks make the braided lead materially different from thread.
 if lead:
  for q in [[(17,18),(21,21)],[(12,33),(17,34)],[(24,49),(25,54)],[(38,48),(40,53)]]:i.line(q,s,2)
 return i.end()
def saddle():
 i=Icon();o='#4d302c';s='#744735';b='#b27848';h='#efc18b';steel='#a2b9bc'
 # leather skirt, cantle and forward pommel, viewed from the left front.
 i.poly([(9,25),(14,17),(24,17),(37,22),(50,13),(55,19),(55,30),(47,39),(37,45),(21,47),(8,40)],s,o,2)
 i.poly([(10,25),(15,20),(25,20),(38,27),(52,17),(53,23),(47,31),(37,34),(21,31),(10,32)],b,o,1)
 i.poly([(12,26),(16,21),(25,21),(38,27),(48,21),(45,26),(38,30),(24,27),(15,29)],h)
 i.poly([(18,31),(37,35),(38,43),(30,48),(21,45),(17,39)],'#9b6040',o,2)
 i.line([(21,35),(34,38),(34,42)],h,2)
 # Saddle strap and stirrup; no disconnected metal fragments.
 i.poly([(30,36),(38,36),(39,53),(34,57),(30,53)],s,o,2);i.line([(33,38),(34,51)],h,2)
 i.poly([(32,50),(39,50),(44,55),(42,60),(30,60),(27,56)],steel,o,2)
 i.poly([(33,53),(38,53),(40,56),(32,56)],s,o,1)
 i.line([(31,59),(41,59)],'#e4e6d3',1)
 i.poly([(42,24),(48,18),(51,19),(49,26),(45,29)],'#da9d60',o,1)
 return i.end()
def bucket(n):
 i=Icon();o='#344750';s='#748b95';b='#bacbd0';h='#edf4ed';dark='#485d67'
 # handle behind the rim, shaped arc with metal cap.
 path=[(13,28),(7,6),(49,0),(54,25)]
 i.curve(path,o,6);i.curve(path,b,3);i.curve([(14,18),(15,8),(29,6),(35,8)],h,2)
 i.poly([(10,25),(14,50),(23,59),(41,60),(51,50),(56,25)],s,o,2)
 i.poly([(13,29),(17,49),(24,55),(40,57),(49,49),(53,29)],b)
 i.poly([(39,33),(53,29),(49,49),(40,57),(33,56),(42,48)],s)
 i.poly([(17,34),(20,48),(24,52),(27,49),(22,34)],h)
 i.ellipse((8,19,58,39),b,o,2);i.ellipse((12,23,54,34),dark,o,1)
 if n=='bucket':
  i.poly([(13,27),(24,24),(44,24),(53,28),(44,31),(20,32)],'#637781');i.line([(16,28),(25,26),(34,26)],'#9eb2b7',1)
 elif n=='water_bucket':
  i.ellipse((13,23,53,35),'#397ba8','#365e78',1);i.poly([(15,27),(23,24),(31,27),(39,24),(50,27),(46,32),(28,34),(19,31)],'#73c7df');i.line([(19,27),(24,26),(31,28)],'#d6f5f2',2)
  i.poly([(39,36),(45,34),(50,38),(47,43),(44,41),(43,47),(40,44)],'#55a4d0',o,1)
 elif n=='milk_bucket':
  i.ellipse((13,23,53,35),'#dedfd1','#7a9495',1);i.poly([(14,27),(23,24),(34,25),(51,27),(47,32),(23,34),(17,31)],'#fff6dd');i.line([(20,26),(31,26),(39,27)],'#ffffff',2)
  i.poly([(39,36),(46,34),(49,38),(46,42),(44,41),(43,47),(40,44)],'#fff5da',o,1)
 i.line([(12,32),(23,36),(41,37),(54,32)],h,2)
 i.line([(12,30),(14,33)],o,2);i.line([(51,30),(53,33)],o,2)
 return i.end()
def flint():
 i=Icon();o='#343c48';s='#69747d';b='#b7c3c6';h='#e8f4ec'
 i.poly([(15,18),(23,10),(47,9),(55,17),(50,26),(40,27),(33,21),(25,23),(21,37),(24,44),(35,46),(41,39),(48,40),(51,50),(43,58),(21,59),(9,50),(7,35)],s,o,2)
 i.poly([(15,20),(24,13),(47,12),(51,18),(47,22),(40,22),(34,18),(21,21),(17,38),(22,47),(32,50),(41,45),(45,43),(48,49),(42,55),(21,56),(12,49),(11,35)],b)
 i.line([(14,35),(19,22),(25,16),(40,15)],h,2);i.line([(20,54),(35,54),(43,49)],h,2)
 # angular dark stone nested within the curved steel form; solid shape at 16 px.
 i.poly([(24,30),(34,23),(46,28),(50,36),(39,48),(25,46),(19,38)],'#3e4c59',o,2)
 i.poly([(24,30),(34,23),(39,31),(28,38),(19,38)],'#84949a');i.poly([(39,31),(46,28),(50,36),(39,48),(33,40)],'#283644');i.line([(26,31),(34,27)],'#c4d2cb',2)
 return i.end()
def bottle(n):
 i=Icon();xp=n=='experience_bottle';o='#3a6272';s='#6796a8';b='#b1d6dc';h='#e4f7f4'
 # Closed experience flask has distinct squat round body and gold-green contents.
 if xp:
  i.poly([(24,15),(39,15),(40,26),(52,35),(55,47),(49,56),(37,60),(23,58),(12,51),(10,41),(15,32),(24,25)],s,o,2)
  i.poly([(26,18),(37,18),(38,27),(48,36),(51,45),(46,53),(35,57),(23,55),(16,49),(14,41),(18,34),(26,27)],b)
  i.poly([(14,41),(24,38),(33,40),(42,37),(51,41),(50,48),(44,53),(35,56),(23,54),(16,49)],'#a5c955','#497f54',1)
  i.poly([(17,42),(24,39),(34,42),(44,39),(48,42),(43,47),(32,48),(22,45)],'#d8ed80');i.line([(20,43),(28,42),(33,44)],'#fff0a5',2)
  i.poly([(21,8),(42,8),(43,17),(22,17)],'#bc965c','#654b37',2);i.poly([(24,10),(37,10),(37,14),(24,14)],'#e3c28a')
  i.poly([(23,17),(42,17),(41,21),(23,21)],b,o,1)
  i.line([(20,34),(17,42),(20,48)],h,3);i.line([(43,35),(47,39)],h,2)
  i.poly([(32,31),(36,36),(32,39),(28,36)],'#f5f6b6','#73965f',1)
 else:
  # Empty narrow-neck, broad angular flask: cool glass and large negative-looking interior.
  i.poly([(24,10),(40,10),(40,25),(49,35),(50,51),(44,59),(21,59),(14,51),(15,35),(24,25)],s,o,2)
  i.poly([(26,13),(38,13),(38,26),(46,36),(47,49),(42,55),(23,56),(18,49),(18,36),(26,26)],b)
  i.poly([(29,17),(34,17),(34,28),(42,39),(42,48),(37,52),(26,52),(23,47),(23,39),(29,28)],'#d5e8e1')
  i.poly([(35,29),(43,36),(46,49),(42,55),(35,53),(39,47)],s);i.line([(21,36),(20,47),(24,51)],h,3);i.line([(29,20),(29,26)],h,2)
  i.ellipse((21,6,43,17),b,o,2);i.ellipse((25,8,39,13),'#4d7788',o,1);i.line([(24,12),(29,14),(36,14),(40,12)],h,1)
 return i.end()
def eye():
 i=Icon();o='#553b46';s='#9a5c4c';b='#cb846b';h='#edb89e'
 # A stylized fictitious fermented eye with wrinkled ochre casing and plum iris.
 i.poly([(8,29),(14,17),(28,10),(44,13),(55,25),(56,39),(47,51),(31,56),(17,51),(8,42)],s,o,2)
 i.poly([(11,28),(17,20),(29,14),(43,17),(52,26),(52,37),(45,47),(30,52),(19,47),(12,41)],b)
 i.poly([(10,35),(17,42),(28,48),(45,46),(51,39),(47,51),(31,56),(17,51),(8,42)],s)
 i.ellipse((18,17,48,44),'#77546e',o,2);i.ellipse((23,20,43,40),'#b88d9a','#634568',1);i.ellipse((28,22,39,39),'#633c65','#4c304e',2);i.ellipse((29,24,33,29),'#f4dac8')
 i.line([(15,24),(20,19),(26,18)],h,2);i.line([(18,45),(25,49),(30,49)],h,2)
 i.line([(15,33),(19,36),(17,40)],o,2);i.line([(44,43),(48,40),(50,34)],o,2)
 return i.end()
def powder():
 i=Icon();o='#8c4529';s='#d87a2d';b='#f4bb43';h='#fff1a0'
 # Jagged alchemical granules, luminous warm faceted mound (not an actual powder recipe).
 i.poly([(8,43),(13,34),(21,32),(22,23),(29,26),(34,12),(40,24),(47,21),(49,31),(57,35),(57,47),(48,55),(32,58),(16,54)],s,o,2)
 i.poly([(11,42),(17,34),(24,35),(24,26),(29,30),(35,15),(39,27),(46,24),(47,34),(54,37),(54,45),(47,50),(31,53),(17,49)],b)
 for pts in [[(14,42),(21,35),(26,39),(21,44)],[(28,33),(35,18),(39,29),(35,38)],[(40,37),(45,28),(51,36),(47,41)]]:i.poly(pts,h,o,1)
 i.poly([(20,49),(28,44),(34,49),(43,42),(52,47),(47,53),(32,56)],s)
 i.line([(17,44),(22,41)],h,2);i.line([(33,30),(35,25)],h,2);i.line([(43,43),(47,40)],h,2)
 return i.end()
def melon():
 i=Icon();o='#875326';s='#cb8734';b='#f0bd43';h='#ffeea2'
 # Gold-encrusted crescent melon wedge, retaining warm fruit slice identity.
 i.poly([(8,21),(54,13),(58,24),(53,38),(42,50),(28,55),(17,51),(7,42)],s,o,2)
 i.poly([(9,21),(54,13),(53,26),(46,38),(37,45),(27,49),(18,46),(10,39)],b,o,1)
 i.poly([(11,22),(51,15),(50,25),(43,35),(36,41),(27,44),(17,41),(12,35)],'#f6d477')
 i.poly([(11,23),(51,15),(44,22),(25,27),(13,30)],h)
 i.poly([(10,38),(18,46),(27,49),(37,45),(46,38),(53,26),(55,27),(51,38),(41,47),(27,53),(17,49)],'#d9953d',o,1)
 for x,y in [(20,32),(30,28),(40,24),(29,38),(42,33)]:i.poly([(x-2,y),(x+1,y-2),(x+3,y+1),(x,y+3)],'#a86a35')
 i.line([(14,22),(25,20)],'#fff9cd',2);i.line([(27,48),(36,44)],h,2)
 i.poly([(48,11),(51,8),(53,11),(58,12),(54,15),(54,19),(50,17),(47,18),(48,14),(44,12)],'#fff5b5',o,1)
 return i.end()
def slime():
 i=Icon();o='#375d54';s='#4b9b66';b='#92d982';h='#dbf4a8'
 i.poly([(12,17),(25,8),(40,8),(52,17),(58,31),(55,46),(45,56),(28,59),(15,52),(8,39),(8,27)],s,o,2)
 i.poly([(15,19),(26,12),(39,12),(49,20),(54,31),(51,43),(42,51),(27,55),(17,48),(12,38),(12,28)],b)
 i.poly([(42,18),(50,23),(54,32),(50,43),(42,51),(30,55),(24,51),(39,46),(47,36)],s)
 i.poly([(16,22),(26,15),(35,15),(39,22),(27,26),(20,35),(14,31)],h)
 i.ellipse((18,34,25,41),'#d0ef9b','#6aaa75',1);i.ellipse((35,29,44,38),'#76be75','#508e65',1);i.ellipse((28,42,33,47),'#a6de88')
 i.line([(17,24),(26,19),(32,19)],'#f6ffca',2)
 return i.end()
def render(n):
 if n=='lead':
  im=rope(n);cut=im.crop(im.getbbox()).resize((44,52),Image.Resampling.NEAREST);out=Image.new('RGBA',(64,64));out.paste(cut,(12,8));return out
 if n=='string':return rope(n)
 if n=='saddle':return saddle()
 if n.endswith('bucket'):return bucket(n)
 if n=='flint_and_steel':return flint()
 if n.endswith('bottle'):return bottle(n)
 return {'fermented_spider_eye':eye,'blaze_powder':powder,'glistering_melon_slice':melon,'slime_ball':slime}[n]()

def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def digest(path,algorithm='sha256'):
 h=hashlib.new(algorithm)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def pixels(im):
 return im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()

def connected(im):
 a=im.getchannel('A');cells={(x,y) for y in range(64) for x in range(64) if a.getpixel((x,y))};q=collections.deque([next(iter(cells))]);seen=set(q)
 while q:
  x,y=q.popleft()
  for dx,dy in ((0,-1),(0,1),(-1,0),(1,0)):
   t=x+dx,y+dy
   if t in cells and t not in seen:seen.add(t);q.append(t)
 return len(seen)==len(cells),len(cells)
def preview_art(images,path):
 im=Image.new('RGB',(960,760),'#263440');d=ImageDraw.Draw(im)
 try:f=ImageFont.truetype('DejaVuSans.ttf',14);title=ImageFont.truetype('DejaVuSans.ttf',23)
 except OSError:f=title=ImageFont.load_default()
 d.text((14,10),'NEKOMC / CEL EVERYDAY v35 - everyday and alchemy objects',font=title,fill='white')
 for j,(n,p) in enumerate(images.items()):
  x=j%4*240+5;y=j//4*178+42;d.rounded_rectangle((x,y,x+228,y+169),8,fill='#435161');d.text((x+10,y+7),n.replace('_',' '),font=f,fill='white')
  for k,c in enumerate(('#e1ddc7','#142331')):
   xx=x+10+k*100;d.rectangle((xx,y+31,xx+88,y+119),fill=c);p2=p.resize((88,88),Image.Resampling.NEAREST);im.paste(p2,(xx,y+31),p2)
  for k,c in enumerate(('#e1ddc7','#142331')):
   xx=x+10+k*34;d.rectangle((xx,y+132,xx+24,y+156),fill=c);p2=p.resize((16,16),Image.Resampling.NEAREST);im.paste(p2,(xx+4,y+136),p2)
  d.text((x+94,y+136),'16 px / cutout',font=f,fill='white')
 im.save(path)
def overlay_bytes(images):
 codes={P+'textures/item/'+n+'.png':png(im) for n,im in images.items()}
 canonical=Path(__file__).with_name('CEL-EVERYDAY-v35-Original-Icons.zip')
 if canonical.is_file():
  with zipfile.ZipFile(canonical) as z:
   assert z.testzip() is None and len(z.namelist())==13 and set(z.namelist())==set(codes)
   codes={k:z.read(k) for k in codes}
  for n,im in images.items():
   actual=Image.open(io.BytesIO(codes[P+'textures/item/'+n+'.png'])).convert('RGBA')
   assert actual.size==im.size and actual.tobytes()==im.tobytes(),n
 return codes

def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha.lower()
 images={n:render(n) for n in NAMES};overlay=overlay_bytes(images);checks=[]
 assert len(set(overlay.values()))==13
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as nat:
  names=set(s.namelist());nn=set(nat.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  def eff(k):return json.loads(s.read(k) if k in names else nat.read(k))
  refs=[]
  for k in names|nn:
   if '/models/' in k and k.endswith('.json'):
    for t in eff(k).get('textures',{}).values():
     if isinstance(t,str) and 'item/' in t and t.removeprefix('minecraft:').removeprefix('item/') in NAMES:refs.append(k)
  assert sorted(refs)==sorted(P+'models/item/'+n+'.json' for n in NAMES),refs
  small=[]
  for n,im in images.items():
   k=P+'textures/item/'+n+'.png';assert k in names and k in nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');orig=Image.open(io.BytesIO(nat.read(k))).convert('RGBA')
   alpha=im.getchannel('A');bb=alpha.getbbox();conn,total=connected(im)
   assert im.size==(64,64) and orig.size==(16,16) and old.size==(32,32) and set(pixels(alpha))=={0,255} and conn
   assert 3<=bb[0] and 3<=bb[1] and bb[2]<=62 and bb[3]<=62 and 500<=total<=2900,(n,bb,total)
   sm=im.resize((16,16),Image.Resampling.NEAREST);small.append(png(sm));assert sum(a==255 for a in pixels(sm.getchannel('A')))>=30
   m=eff(P+'models/item/'+n+'.json')
   if n=='lead':
    assert m=={'parent':'item/generated','textures':{'layer0':'item/lead'},'display':{'head':{'rotation':[0,0,0],'translation':[2.75,-2.75,-6.5],'scale':[0.8,0.8,0.8]}}}
    assert bb==tuple(v*2 for v in old.getchannel('A').getbbox())==(12,8,56,60),bb
   else:assert m=={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/'+n}}
   assert eff(P+'items/'+n+'.json')=={'model':{'type':'minecraft:model','model':'minecraft:item/'+n}}
   assert overlay[k]!=s.read(k) and overlay[k]!=nat.read(k)
   checks.append({'name':k,'size':[64,64],'bbox':bb,'opaque_pixels':total,'connected_alpha':True,'alpha_binary':True,'model':'item/generated','tint':False,'animation':False,'lead_head_transform_preserved':n=='lead','sha256':hashlib.sha256(overlay[k]).hexdigest()})
  assert len(set(small))==13
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL EVERYDAY v35 | 13 original everyday and alchemy icons and cumulative CEL LUMEN';repl=overlay|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview:preview_art(images,preview)
 return {'status':'PASS_OFFLINE','version':35,'everyday_icons':13,'binary_alpha':13,'distinct_nearest_16px':13,'native_generated_models_verified':13,'effective_model_references':13,'custom_model_texture_references':0,'lead_head_transform_preserved':True,'native_models_changed':0,'blockstates_changed':0,'atlas_changed':0,'metadata_changed_only_pack_description':True,'total_entries':len(names),'changed_entries':14,'other_entries_unchanged':len(names)-14,'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft','checks':checks}
def write_overlay(path):
 codes=overlay_bytes({n:render(n) for n in NAMES})
 with zipfile.ZipFile(path,'x') as z:
  for k,v in sorted(codes.items()):
   i=zipfile.ZipInfo(k,(2026,12,26,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args();q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}));
 if a.overlay:write_overlay(a.overlay)
