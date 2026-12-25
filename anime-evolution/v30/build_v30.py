"""CEL ARCHIVE: original stationery, binding and gallery inventory icons, never editing dynamic renderers."""
from pathlib import Path
import argparse,copy,hashlib,io,json,zipfile
from PIL import Image,ImageDraw,ImageFont
P='assets/minecraft/'
NAMES='book writable_book written_book enchanted_book knowledge_book paper map filled_map name_tag feather ink_sac glow_ink_sac leather rabbit_hide item_frame glow_item_frame painting'.split()
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
class Icon:
 def __init__(self):self.im=Image.new('RGBA',(192,192));self.d=ImageDraw.Draw(self.im)
 def poly(self,pts,col,outline=None,w=1):
  pts=[(round(x*3),round(y*3)) for x,y in pts];self.d.polygon(pts,fill=col)
  if outline:self.d.line(pts+[pts[0]],fill=outline,width=max(1,round(w*3)),joint='curve')
 def line(self,pts,col,w=1):
  self.d.line([(round(x*3),round(y*3)) for x,y in pts],fill=col,width=max(1,round(w*3)),joint='curve')
 def end(self):
  im=self.im.resize((64,64),Image.Resampling.LANCZOS);im.putalpha(im.getchannel('A').point(lambda a:255 if a>=128 else 0));return im
BOOKS={
 'book':('#513830','#8e5b42','#b77f55','#dfac77','#f7dfb4'),
 'writable_book':('#473b35','#7f604d','#ad8965','#d7b592','#f5e5c4'),
 'written_book':('#652f3d','#973f4a','#c15d62','#e78c7a','#f7e1b5'),
 'enchanted_book':('#42354e','#714e91','#a27bc0','#d3adeb','#e2f5e9'),
 'knowledge_book':('#275044','#427961','#6ba785','#abd3a4','#f3e5b5')}
def book(n):
 i=Icon();o,s,b,h,p=BOOKS[n]
 # shared original perspective with leather spine left, paper edge right and bottom.
 i.poly([(9,14),(40,5),(54,14),(55,48),(22,59),(9,50)],s,o,2)
 i.poly([(19,48),(50,39),(52,47),(21,57),(11,50)],p,o,1.3)
 i.poly([(44,13),(54,15),(54,47),(48,41)],p,o,1.1)
 i.poly([(9,14),(40,5),(51,14),(50,42),(20,53),(9,45)],b,o,2)
 i.poly([(9,14),(15,17),(15,48),(9,45)],s,o,1)
 i.poly([(15,17),(40,9),(47,15),(46,39),(21,48),(16,44)],h)
 i.poly([(19,20),(39,14),(43,18),(43,36),(23,43),(19,40)],b)
 i.line([(15,17),(40,9),(47,15)],p,1.2);i.line([(20,54),(50,44)],'#b9a784',1.0);i.line([(22,56),(50,46)],'#d9c6a2',1)
 if n=='book':
  i.poly([(23,23),(38,19),(38,23),(23,27)],p,o,.75)
  i.line([(23,31),(37,27)],h,1.4)
 elif n=='written_book':
  i.poly([(23,22),(40,17),(40,25),(24,30)],p,o,.85)
  i.line([(26,24),(36,21)],s,1);i.line([(28,28),(38,25)],s,1)
  i.poly([(31,36),(35,31),(40,33),(40,39),(35,42),(30,40)],'#ac3947','#652f3d',1.3);i.line([(33,35),(36,33)],'#f7a793',1.5)
 elif n=='writable_book':
  i.poly([(33,36),(43,22),(53,18),(58,22),(54,31),(42,41),(36,42),(27,50)],'#ede8d6','#54534e',1.4)
  i.poly([(43,22),(53,18),(58,22),(46,30),(38,36)],'#fff9e4')
  i.line([(28,49),(52,24)],'#7e7861',1.5)
 elif n=='enchanted_book':
  i.poly([(20,29),(30,16),(40,21),(43,30),(33,40),(24,36)],'#6c538b',p,1.7)
  i.poly([(30,20),(34,27),(40,29),(34,33),(31,38),(27,31),(22,29),(28,26)],p)
  i.line([(14,46),(44,36)],'#c4e7de',1.2)
 elif n=='knowledge_book':
  i.poly([(20,25),(29,21),(32,13),(37,19),(44,20),(37,26),(35,36),(29,29),(23,33)],p,o,1)
  i.line([(32,19),(32,29)],s,1)
 return i.end()
def parchment(name):
 i=Icon();o='#6e6252';p='#e8dcc0';h='#fff1d2';s='#c2ad86'
 if name=='paper':
  i.poly([(8,24),(30,10),(53,14),(58,31),(38,54),(9,49)],s,o,2)
  i.poly([(8,18),(37,7),(54,13),(57,29),(38,50),(10,46)],p,o,2)
  i.poly([(8,18),(37,7),(54,13),(39,21),(15,29)],h)
  i.poly([(39,21),(54,13),(57,29),(47,32)],s,o,1)
  i.line([(15,35),(35,28)],'#d0be9b',1.4);i.line([(16,40),(31,35)],'#d0be9b',1.2)
 elif name=='map':
  i.poly([(7,16),(23,8),(41,13),(55,7),(57,47),(39,56),(22,50),(8,57)],p,o,2)
  i.poly([(7,16),(23,8),(22,50),(8,57)],h)
  i.poly([(23,8),(41,13),(39,56),(22,50)],'#e4d1aa')
  i.poly([(41,13),(55,7),(57,47),(39,56)],h)
  i.line([(23,8),(22,50)],s,1.6);i.line([(41,13),(39,56)],s,1.6)
  i.line([(12,21),(21,16)],'#f9efd6',1.3)
 else:
  i.poly([(7,16),(23,8),(41,13),(55,7),(57,47),(39,56),(22,50),(8,57)],p,o,2)
  i.poly([(10,18),(22,12),(37,17),(43,15),(43,28),(32,36),(23,32),(13,42)],'#9eaf79')
  i.poly([(11,44),(23,35),(30,37),(39,31),(52,24),(53,42),(39,51),(22,46),(12,52)],'#8bb7c1')
  i.poly([(25,14),(38,19),(35,27),(28,28),(23,23)],'#cbbd85')
  i.line([(12,29),(23,24),(29,33),(40,35),(51,24)],'#f5dfa4',2)
  i.line([(23,9),(22,49)],'#a5a17b',1);i.line([(41,14),(39,55)],'#a5a17b',1)
  i.poly([(39,26),(42,23),(45,26),(42,30)],'#a45a55','#764740',.8)
 return i.end()
def tag():
 i=Icon();o='#6d4e34'
 i.poly([(10,35),(39,9),(51,12),(55,25),(27,55),(11,51)],'#b78d59',o,2)
 i.poly([(10,35),(39,9),(51,12),(54,23),(26,50),(12,47)],'#e6c591',o,1.3)
 i.poly([(15,35),(39,13),(46,15),(47,22),(26,45),(16,43)],'#f6deb0')
 i.poly([(41,17),(45,18),(46,22),(42,25),(38,23),(38,20)],'#795b3f',o,.8)
 i.line([(40,19),(43,16),(39,9),(47,5),(55,11),(51,17)],'#8b7959',2.4)
 i.line([(19,36),(29,27)],'#b2986d',1.3);i.line([(22,40),(30,33)],'#b2986d',1.3)
 return i.end()
def feather():
 i=Icon();o='#575f69';s='#a1aeb5';b='#d8e0de';h='#f8f6e8'
 # Native head transform unchanged; keep lower-left quill root to upper-right vane.
 shape=[(8,56),(18,39),(18,30),(30,25),(28,19),(40,12),(48,7),(57,6),(55,21),(49,31),(42,33),(40,41),(29,44),(20,46),(12,57)]
 i.poly(shape,b,o,1.8)
 i.poly([(18,39),(18,30),(30,25),(28,19),(40,12),(48,7),(57,6),(44,26),(29,39)],h)
 i.poly([(29,39),(44,26),(57,6),(55,21),(49,31),(42,33),(40,41),(29,44),(20,46)],s)
 i.line([(9,56),(25,40),(40,26),(53,10)],'#a18966',2.1)
 for pts in [[(23,39),(22,31)],[(33,31),(32,23)],[(42,22),(41,15)],[(28,40),(37,39)],[(40,29),(46,28)]]:i.line(pts,o,.9)
 return i.end()
def ink(glow):
 i=Icon();o,s,b,h,p=('#235457','#287a81','#4cb9b6','#a5ead4','#e9ffd9') if glow else ('#232934','#3b414d','#586474','#8e9ba8','#d0d5d4')
 i.poly([(21,8),(37,9),(42,18),(37,25),(50,34),(56,46),(47,56),(29,58),(14,49),(8,36),(18,26),(25,22),(18,15)],b,o,2)
 i.poly([(18,26),(25,22),(28,28),(18,40),(20,48),(12,42),(10,36)],h)
 i.poly([(29,29),(42,28),(50,34),(56,46),(47,56),(29,58),(37,46)],s)
 i.poly([(21,8),(37,9),(42,18),(37,25),(25,22),(18,15)],s,o,1.2)
 i.line([(23,13),(35,14)],h,2);i.line([(23,23),(37,25)],p,2)
 i.line([(17,34),(22,29),(27,30)],p,1.6)
 if glow:
  i.poly([(29,36),(34,30),(38,35),(33,40)],p)
  i.poly([(42,40),(46,36),(50,40),(46,45)],h)
 return i.end()
def hide(rabbit):
 i=Icon()
 o,s,b,h=('#756657','#b9ac96','#dcd0b4','#fff0d1') if rabbit else ('#55392c','#805239','#ae7d51','#d7ac76')
 a=[(11,10),(21,14),(30,7),(42,13),(52,9),(57,19),(48,28),(55,41),(50,55),(39,49),(31,58),(23,49),(11,55),(7,44),(15,32),(7,20)]
 i.poly(a,b,o,2)
 i.poly([(11,10),(21,14),(30,7),(42,13),(52,9),(48,22),(37,25),(24,20),(15,24)],h)
 i.poly([(15,32),(26,26),(38,32),(48,28),(55,41),(50,55),(39,49),(31,58),(24,49)],s)
 i.line([(20,18),(26,22),(29,19),(37,23),(43,18)],h,1.8)
 if rabbit:
  for p in [[(16,28),(20,25),(24,28)],[(29,37),(33,34),(38,38)],[(39,44),(43,40),(47,43)]]:i.line(p,h,2)
 else:
  i.line([(20,37),(28,34),(36,39),(43,36)],h,1.5)
  i.line([(29,45),(32,48),(37,45)],'#6c4935',1.1)
 i.line(a+[a[0]],o,1.7);return i.end()
def frame(n):
 i=Icon();glow=n=='glow_item_frame';painting=n=='painting'
 o,s,b,h=('#314b47','#36736f','#6ab2a6','#a9e3ce') if glow else ('#5b402d','#845a38','#bc8c53','#e9c793')
 a=[(7,11),(54,7),(58,12),(57,53),(11,58),(7,53)]
 i.poly(a,s,o,2)
 front=[(7,11),(54,7),(54,51),(7,55)];i.poly(front,b,o,1.8)
 i.poly([(7,11),(54,7),(48,14),(13,18),(13,48),(7,55)],h)
 i.poly([(54,7),(54,51),(7,55),(13,48),(48,45),(48,14)],s)
 inner=[(14,19),(47,16),(47,44),(14,48)]
 i.poly(inner,'#725742' if not glow else '#386969',o,1.2)
 if painting:
  i.poly(inner,'#80b3c2')
  i.poly([(14,33),(24,24),(35,35),(41,27),(47,36),(47,44),(14,48)],'#718e82')
  i.poly([(14,41),(28,35),(36,42),(47,37),(47,44),(14,48)],'#456e63')
  i.poly([(36,20),(40,17),(44,20),(43,24),(39,25),(36,23)],'#f4da9d')
  i.line([(15,43),(26,40),(34,43)],'#cab98d',1.3)
 elif glow:
  i.poly([(18,23),(22,20),(26,23),(22,27)],'#c9f3c6');i.poly([(39,38),(42,34),(45,38),(42,41)],'#c9f3c6')
  i.line([(14,19),(47,16)],'#d4f4ce',1.4)
 else:
  i.poly([(15,20),(46,17),(43,22),(18,25)],'#99785a')
  i.line([(19,40),(43,37)],'#88684c',1)
 i.line(front+[front[0]],o,1.7);return i.end()
def render(n):
 if n in BOOKS:return book(n)
 if n in ('paper','map','filled_map'):return parchment(n)
 if n=='name_tag':return tag()
 if n=='feather':return feather()
 if n in ('ink_sac','glow_ink_sac'):return ink(n=='glow_ink_sac')
 if n in ('leather','rabbit_hide'):return hide(n=='rabbit_hide')
 return frame(n)
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def preview_art(images,path):
 cols=5;cw=196;ch=145;rows=(len(images)+cols-1)//cols
 sheet=Image.new('RGB',(cols*cw,rows*ch+40),'#263440');d=ImageDraw.Draw(sheet)
 try:font=ImageFont.truetype('DejaVuSans.ttf',14);title=ImageFont.truetype('DejaVuSans.ttf',22)
 except OSError:font=ImageFont.load_default();title=font
 d.text((14,10),'NEKOMC / CEL ARCHIVE v30 - stationery, binding and gallery icons',font=title,fill='white')
 for j,(k,im) in enumerate(images.items()):
  x=(j%cols)*cw+4;y=(j//cols)*ch+40;d.rounded_rectangle((x,y,x+cw-8,y+ch-8),6,fill='#435161')
  for u,c in enumerate(('#f0eadb','#142331')):
   xx=x+8+u*72;d.rectangle((xx,y+7,xx+64,y+71),fill=c);sheet.paste(im,(xx,y+7),im)
  small=im.resize((16,16),Image.Resampling.LANCZOS);sheet.paste(small,(x+159,y+80),small)
  d.text((x+8,y+91),k.replace('_',' '),font=font,fill='white')
 sheet.save(path)
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha
 images={n:render(n) for n in NAMES};assert len(images)==17 and len({png(im) for im in images.values()})==17
 overlay={P+'textures/item/'+n+'.png':png(im) for n,im in images.items()};checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as nat:
  names=set(s.namelist());nn=set(nat.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  def effective(k):return json.loads(s.read(k) if k in names else nat.read(k))
  custom_refs=[]
  for k in sorted(names):
   if k.startswith('assets/nekomc/models/') and k.endswith('.json'):
    j=json.loads(s.read(k))
    for t in j.get('textures',{}).values():
     if isinstance(t,str) and t.removeprefix('minecraft:').removeprefix('item/') in NAMES and (t.startswith('minecraft:item/') or t.startswith('item/')):custom_refs.append(k)
  assert not custom_refs,custom_refs
  for n,im in images.items():
   k=P+'textures/item/'+n+'.png';assert k in names and k in nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');orig=Image.open(io.BytesIO(nat.read(k))).convert('RGBA')
   a=im.getchannel('A');bb=a.getbbox();opaque=sum(v==255 for v in a.getdata())
   assert old.size==(32,32) and orig.size==(16,16) and im.size==(64,64) and set(a.getdata())=={0,255}
   assert bb[0]>=3 and bb[1]>=3 and bb[2]<=62 and bb[3]<=62 and opaque>550
   assert overlay[k]!=s.read(k) and overlay[k]!=nat.read(k)
   m=effective(P+'models/item/'+n+'.json');it=effective(P+'items/'+n+'.json')
   assert m['parent'].removeprefix('minecraft:')=='item/generated' and m['textures']=={'layer0':m['textures']['layer0']} and m['textures']['layer0'].removeprefix('minecraft:')=='item/'+n
   assert it=={'model':{'type':'minecraft:model','model':'minecraft:item/'+n}},n
   if n=='feather':
    assert m['display']['head']=={'rotation':[0,0,45],'translation':[-1,13,7],'scale':[1,1,1]}
   else:assert set(m)=={'parent','textures'}
   checks.append({'name':k,'size':[64,64],'alpha_binary':True,'opaque_pixels':opaque,'bbox':bb,'model':'item/generated','single_layer':True,'tint':False,'native_display_preserved':True,'sha256':hashlib.sha256(overlay[k]).hexdigest()})
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL ARCHIVE v30 | 17 original stationery and gallery icons and cumulative CEL HARVEST';repl=overlay|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl.get(info.filename) if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names
   assert {n for n in names if z.read(n)!=s.read(n)}==set(repl)
   assert all(z.read(n)==v for n,v in repl.items())
 if preview:preview_art(images,preview)
 return {'status':'PASS_OFFLINE','version':30,'archive_icons':17,'book_icons':5,'stationery_and_binding_icons':9,'gallery_icons':3,'binary_alpha':17,'native_generated_models_verified':17,'custom_model_texture_references':0,'feather_head_transform_preserved':True,'native_models_changed':0,'blockstates_changed':0,'atlas_changed':0,'dynamic_map_renderers_changed':0,'total_entries':len(names),'changed_entries':18,'other_entries_unchanged':len(names)-18,'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}))
