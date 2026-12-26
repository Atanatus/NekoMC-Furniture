"""CEL PIGMENT v33: original pigment vessel icons, no native pixel reuse."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,copy,hashlib,io,json,math,zipfile,collections
P='assets/minecraft/'
COLORS={
 'white':('#74848e','#b9c9cd','#eeeeea','#ffffff'),
 'orange':('#793c25','#c76b2b','#ef9d3e','#ffe1a0'),
 'magenta':('#752e80','#b54ab4','#e178e0','#ffd3f3'),
 'light_blue':('#356e94','#63a6cc','#9dd6e8','#e5faff'),
 'yellow':('#94701c','#dbb52c','#f4e35d','#fff8c4'),
 'lime':('#4c7528','#83b83b','#bde45f','#eff8ab'),
 'pink':('#98506c','#d17f9d','#f3b4c5','#ffe6e4'),
 'gray':('#353d46','#58636b','#818a92','#b7c1c5'),
 'light_gray':('#647077','#a0a9a9','#c9cecb','#eceddf'),
 'cyan':('#235d6b','#348c95','#59b8c2','#b1e6e3'),
 'purple':('#4c347e','#7956b0','#a08ad0','#dbc9f5'),
 'blue':('#2e4483','#465eb5','#7995e2','#b9ccf8'),
 'brown':('#543b31','#845b3c','#b28255','#e3bd89'),
 'green':('#294b37','#48794a','#76a465','#c1dba0'),
 'red':('#7a303a','#bc3f4b','#ed6460','#ffb9a2'),
 'black':('#171b25','#2d303d','#4b4d60','#838392')}
NAMES=[n+'_dye' for n in COLORS]
class Icon:
 def __init__(self):self.im=Image.new('RGBA',(64,64));self.d=ImageDraw.Draw(self.im)
 def poly(self,p,c,o=None,w=1):
  p=[(round(x),round(y)) for x,y in p];self.d.polygon(p,fill=c)
  if o:self.d.line(p+[p[0]],fill=o,width=w,joint='curve')
 def line(self,p,c,w):self.d.line(p,fill=c,width=w,joint='curve')
 def ellipse(self,b,c,o=None,w=1):self.d.ellipse(b,fill=c,outline=o,width=w)
 def end(self):return self.im

def render(name):
 n=name.removesuffix('_dye');o,s,b,h=COLORS[n];i=Icon();ink='#303b47';neutral='#66727a';ivory='#ece5d7';white='#fff7e2'
 # A folded pigment paper packet tipped into a porcelain mixing cup. A broad colored pane
 # identifies the dye even when the small powder shapes collapse at inventory resolution.
 # Packet sits behind the cup, not loose detached pixels.
 paper=[(11,10),(40,5),(46,10),(48,33),(40,43),(16,44),(8,36),(9,18)]
 i.poly(paper,'#b1b1a6',ink,2)
 i.poly([(11,10),(40,5),(39,12),(18,16),(15,36),(9,35),(9,18)],white,ink,1)
 i.poly([(18,16),(39,12),(43,16),(44,35),(36,40),(16,42),(15,36)],ivory,neutral,1)
 i.poly([(19,19),(38,15),(41,19),(41,31),(18,34)],b,o,1)
 i.poly([(18,34),(41,31),(40,27),(22,29)],s)
 i.line([(21,20),(33,18)],h,2)
 i.poly([(40,5),(46,10),(43,16),(39,12)],'#adaba1',neutral,1)
 # Ceramic body, wide bright pigment glaze stripe, graphic cool shadow underneath.
 cup=[(10,32),(13,46),(22,57),(40,60),(50,56),(57,44),(58,34)]
 i.poly(cup,'#9aa4a7',ink,2)
 i.poly([(11,34),(16,46),(23,54),(40,57),(49,53),(54,43),(56,35)],ivory)
 i.poly([(44,36),(55,36),(53,44),(48,52),(40,56),(25,53),(21,50),(41,52)],'#bac3c2')
 i.poly([(16,43),(20,49),(28,54),(40,55),(49,51),(53,44),(40,47),(27,47)],b,o,1)
 i.poly([(40,47),(53,44),(48,51),(40,55),(28,54),(26,51),(39,51)],s)
 i.line([(22,48),(31,50),(38,50)],h,2)
 # Thin shallow oval rim, then filled pigment mound. Keep dark rim between cup and powder.
 i.ellipse((9,25,59,43),'#ccd0c8',ink,2);i.ellipse((13,29,55,40),s,o,1)
 powder=[(15,35),(21,29),(26,30),(31,23),(35,25),(39,21),(43,27),(49,28),(53,34),(45,39),(28,40)]
 i.poly(powder,b,o,1)
 i.poly([(15,35),(26,33),(31,34),(36,32),(43,35),(53,34),(45,39),(28,40)],s)
 i.poly([(23,31),(26,30),(31,23),(35,25),(32,28),(29,32)],h)
 i.poly([(36,29),(39,21),(43,27),(47,29),(41,28),(39,31)],h)
 # Three chunky facets rather than random noise. Their pattern follows the family palette.
 i.poly([(21,35),(25,32),(29,34),(25,36)],h)
 i.poly([(33,35),(36,33),(40,34),(38,37)],o)
 i.poly([(43,30),(46,31),(46,34),(42,33)],s)
 i.line([(13,35),(20,39),(30,41),(46,40),(54,36)],white,1)
 return i.end()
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
 d.text((14,10),'NEKOMC / CEL PIGMENT v33 - atelier dye collection',font=title,fill='white')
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
 canonical=Path(__file__).with_name('CEL-PIGMENT-v33-Original-Icons.zip')
 if canonical.is_file():
  with zipfile.ZipFile(canonical) as z:
   assert z.testzip() is None and len(z.namelist())==16 and set(z.namelist())==set(codes)
   codes={k:z.read(k) for k in codes}
  for n,im in images.items():
   actual=Image.open(io.BytesIO(codes[P+'textures/item/'+n+'.png'])).convert('RGBA')
   assert actual.size==im.size and actual.tobytes()==im.tobytes(),n
 return codes

def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha.lower()
 images={n:render(n) for n in NAMES};overlay=overlay_bytes(images);checks=[]
 assert len(set(overlay.values()))==16
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as nat:
  names=set(s.namelist());nn=set(nat.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  def eff(k):return json.loads(s.read(k) if k in names else nat.read(k))
  refs=[]
  for k in names:
   if k.startswith('assets/nekomc/models/') and k.endswith('.json'):
    for t in json.loads(s.read(k)).get('textures',{}).values():
     if isinstance(t,str) and t.removeprefix('minecraft:').removeprefix('item/') in NAMES:refs.append(k)
  assert not refs,refs
  small=[]
  for n,im in images.items():
   k=P+'textures/item/'+n+'.png';assert k in names and k in nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');orig=Image.open(io.BytesIO(nat.read(k))).convert('RGBA')
   alpha=im.getchannel('A');bb=alpha.getbbox();conn,total=connected(im)
   assert im.size==(64,64) and orig.size==(16,16) and old.size==(32,32) and set(pixels(alpha))=={0,255} and conn
   assert 3<=bb[0] and 3<=bb[1] and bb[2]<=62 and bb[3]<=62 and 1400<=total<=2800
   sm=im.resize((16,16),Image.Resampling.NEAREST);small.append(png(sm));assert sum(a==255 for a in pixels(sm.getchannel('A')))>=80
   # Palette swatch is deliberately visible at 16 px, not merely a tiny label.
   color=COLORS[n.removesuffix('_dye')][2];rgb=tuple(bytes.fromhex(color[1:]));assert sum(px[:3]==rgb and px[3]==255 for px in pixels(sm))>=8
   assert eff(P+'models/item/'+n+'.json')=={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/'+n}}
   assert eff(P+'items/'+n+'.json')=={'model':{'type':'minecraft:model','model':'minecraft:item/'+n}}
   assert overlay[k]!=s.read(k) and overlay[k]!=nat.read(k)
   checks.append({'name':k,'size':[64,64],'bbox':bb,'opaque_pixels':total,'connected_alpha':True,'alpha_binary':True,'model':'item/generated','tint':False,'animation':False,'palette':COLORS[n.removesuffix('_dye')],'sha256':hashlib.sha256(overlay[k]).hexdigest()})
  assert len(set(small))==16
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL PIGMENT v33 | 16 original atelier dyes and cumulative CEL BLOOM';repl=overlay|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview:preview_art(images,preview)
 return {'status':'PASS_OFFLINE','version':33,'dye_icons':16,'binary_alpha':16,'distinct_nearest_16px':16,'native_generated_models_verified':16,'custom_model_texture_references':0,'native_models_changed':0,'blockstates_changed':0,'atlas_changed':0,'metadata_changed_only_pack_description':True,'total_entries':len(names),'changed_entries':17,'other_entries_unchanged':len(names)-17,'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft','checks':checks}
def write_overlay(path):
 codes=overlay_bytes({n:render(n) for n in NAMES})
 with zipfile.ZipFile(path,'x') as z:
  for k,v in sorted(codes.items()):
   i=zipfile.ZipInfo(k,(2026,12,26,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args();q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}));
 if a.overlay:write_overlay(a.overlay)
