"""CEL PANTRY v16: original vector-like cel illustrations, no Minecraft texture input."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import zipfile,io,json,hashlib,copy,argparse,math
S=4
ITEM='assets/minecraft/textures/item/'
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
class Icon:
 def __init__(self):
  self.im=Image.new('RGBA',(64*S,64*S));self.d=ImageDraw.Draw(self.im)
 def path(self,start,segments,fill,outline=None,width=1.6):
  pts=[start];a=start
  for seg in segments:
   if len(seg)==2:pts.append(seg);a=seg;continue
   b,c,d=seg[:2],seg[2:4],seg[4:]
   for i in range(1,17):
    t=i/16;u=1-t;pts.append(tuple(u**3*a[j]+3*u*u*t*b[j]+3*u*t*t*c[j]+t**3*d[j] for j in (0,1)))
   a=d
  pos=[(round(x*S),round(y*S)) for x,y in pts]
  self.d.polygon(pos,fill=fill)
  if outline:self.d.line(pos+[pos[0]],fill=outline,width=max(1,round(width*S)),joint='curve')
 def line(self,pts,col,w=1.5):self.d.line([(round(x*S),round(y*S)) for x,y in pts],fill=col,width=round(w*S),joint='curve')
 def ellipse(self,b,fill,outline=None,w=1.5):self.d.ellipse(tuple(round(x*S) for x in b),fill=fill,outline=outline,width=max(1,round(w*S)))
 def final(self):
  im=self.im.resize((64,64),Image.Resampling.LANCZOS)
  a=np.array(im);a[a[:,:,3]<24]=0
  return Image.fromarray(a,'RGBA')
def apple(gold=False):
 i=Icon();ink='#52301f' if gold else '#54262e';base='#e7a63b' if gold else '#e95346';shade='#a65f24' if gold else '#a52443';light='#fff0a7' if gold else '#ffb090'
 i.path((33,16),[(33,10,35,6,40,4),(43,7),(39,10,37,15,37,18)],'#70472d','#4b3529')
 i.path((35,13),[(42,4,50,5,55,10),(47,17,40,17,35,13)],'#559a53','#284b3d');i.line([(38,13),(49,10)],'#b6d376',1)
 body=[(22,9,10,13,9,28),(7,45,19,58,29,57),(33,56,35,54,39,56),(52,59,59,41,57,29),(55,16,43,11,34,17)]
 i.path((34,17),body,base,ink,2.4)
 i.path((49,19),[(59,29,56,45,49,52),(44,57,38,53,35,54),(27,56,22,57,16,50),(35,50,48,39,49,19)],shade)
 i.path((14,29),[(15,19,24,16,29,20),(26,21,22,26,21,31),(18,35,14,34,14,29)],light)
 i.ellipse((23,17,27,20),'#fff4d8')
 return i.final()
def bread():
 i=Icon();ink='#593827'
 i.path((8,38),[(8,26,16,15,29,10),(43,4,56,12,57,24),(59,33,50,45,36,51),(25,57,12,53,8,45),(8,38)],'#e5a450',ink,2.4)
 i.path((10,38),[(19,48,30,45,42,38),(53,30,55,24,56,18),(60,35,47,45,36,51),(25,57,12,53,10,45)],'#9b552c')
 i.path((13,32),[(21,17,35,12,44,13),(38,14,29,18,23,26),(18,34,15,36,13,32)],'#fff0b0')
 for x,y in [(23,18),(34,14),(44,15)]:
  i.path((x-3,y),[(x+3,y+1,x+6,y+5,x+6,y+10),(x+3,y+10,x+1,y+7,x-3,y+3)],'#a15b32')
  i.line([(x-2,y),(x+3,y+3),(x+6,y+8)],'#ffddb0',1.8)
 return i.final()
def carrot(gold=False):
 i=Icon();ink='#683628' if not gold else '#785021'
 i.path((43,19),[(37,10,36,7,40,5),(47,8,47,11,48,15),(49,5,57,3,58,7),(55,13,53,16,50,19),(59,13,62,18,58,24),(53,25,48,25,44,22)],'#4d9657','#284c3f',1.8)
 i.path((44,17),[(55,16,59,26,51,37),(39,48,21,54,7,58),(13,42,26,22,36,18),(40,16,42,16,44,17)],'#e9ad30' if gold else '#f58735',ink,2)
 i.path((54,26),[(53,38,38,46,16,54),(26,44,39,36,47,22),(52,22,55,23,54,26)],'#a86824' if gold else '#c24b2c')
 i.path((14,48),[(25,30,34,22,43,21),(43,25,37,27,30,34),(25,40,19,45,14,48)],'#ffec9d' if gold else '#ffc375')
 for a,b in [((34,25),(39,29)),((23,36),(29,40)),((42,33),(47,35))]:i.line([a,b],'#a26029' if gold else '#b8442d',1.5)
 return i.final()
def potato(baked=False):
 i=Icon();base='#ba6d31' if baked else '#c99a59';shade='#78402c' if baked else '#916130';light='#f9c571' if baked else '#f4d18c'
 i.path((12,23),[(18,13,30,11,42,15),(53,17,58,28,54,40),(50,50,40,55,26,52),(12,50,7,39,9,30),(10,26,11,24,12,23)],base,'#63442d',2.4)
 i.path((52,23),[(58,37,49,51,33,53),(22,54,13,49,10,42),(23,48,40,43,46,34),(50,29,50,27,52,23)],shade)
 i.path((14,29),[(20,19,33,16,42,20),(35,22,27,22,20,30),(16,33,13,33,14,29)],light)
 if baked:
  i.path((19,24),[(29,19,42,20,47,27),(44,35,32,40,22,36),(16,34,15,28,19,24)],'#e9ba68','#7b442d',1.4)
  i.path((22,25),[(30,22,41,23,43,27),(39,31,31,34,24,32),(20,30,20,27,22,25)],'#fff0a2')
 else:
  for x,y in [(21,35),(35,29),(42,39),(28,45)]:
   i.ellipse((x-1.6,y-1.4,x+2,y+1.6),'#956035');i.line([(x-2,y+2),(x+1,y+2)],'#f1c57e',.7)
 return i.final()
def beet():
 i=Icon()
 i.path((30,21),[(16,12,13,5,18,4),(27,3,30,9,32,16),(34,6,45,1,49,6),(52,12,44,22,35,24)],'#599b53','#28483c',1.9)
 i.line([(33,20),(44,8)],'#b6d476',1.4);i.line([(29,17),(19,7)],'#add075',1.3)
 i.path((33,20),[(49,18,55,30,50,39),(46,47,36,48,29,54),(24,58,17,61,13,60),(19,51,22,48,17,43),(5,32,17,19,33,20)],'#b94066','#532a42',2.1)
 i.path((47,24),[(58,35,43,46,29,51),(23,55,18,57,14,59),(26,43,41,41,47,24)],'#782d55')
 i.path((17,30),[(19,25,28,24,31,26),(28,28,26,29,23,33),(20,36,16,34,17,30)],'#f394a3')
 return i.final()
def cookie():
 i=Icon();i.path((12,20),[(21,10,35,8,48,15),(60,23,58,41,47,51),(34,62,15,54,8,42),(4,34,6,25,12,20)],'#d9a25a','#684128',2.5)
 i.path((53,22),[(62,37,51,51,37,56),(24,58,15,50,11,45),(28,50,47,42,53,22)],'#ad713a')
 i.path((12,29),[(16,17,30,13,39,16),(30,17,23,21,19,27),(15,32,11,33,12,29)],'#f4d49b')
 for x,y,a in [(21,26,3.8),(39,23,4),(29,39,4),(43,43,3.5),(15,40,2.2),(48,31,2.8)]:
  i.path((x-a,y),[(x-1,y-a-1),(x+a,y-1),(x+a/2,y+a),(x-a/2,y+a)],'#67412e','#573528',.8)
  i.line([(x-a/2,y-1),(x+1,y-a/2)],'#a06b44',1)
 return i.final()
def melon():
 i=Icon();i.path((7,18),[(25,13,43,13,57,18),(57,37,48,51,34,55),(20,56,9,45,7,18)],'#346a43','#234338',2.5)
 i.path((10,18),[(26,15,43,15,54,19),(52,34,47,46,34,50),(19,51,12,40,10,18)],'#b7d882')
 i.path((12,19),[(26,16,42,16,52,20),(50,33,43,43,34,45),(20,46,15,37,12,19)],'#ec645b','#9c4347',1)
 i.path((48,23),[(48,37,40,43,34,45),(25,46,20,43,17,39),(33,41,43,32,48,23)],'#b83d4a')
 i.line([(16,22),(28,20),(39,20)],'#ffb6a0',2)
 for x,y,dx in [(22,27,-1),(32,30,0),(41,26,1),(27,37,-1),(38,37,1)]:
  i.path((x,y-2),[(x+dx+2,y+1,x+1,y+3,x,y+3),(x-2,y+1,x-1,y-1,x,y-2)],'#452b35')
 return i.final()
def pie():
 i=Icon()
 i.path((7,30),[(19,13,45,13,57,29),(58,38,55,44,48,48),(36,55,16,51,9,44),(6,40,6,34,7,30)],'#b77439','#603b2c',2.3)
 i.path((8,30),[(17,16,45,15,56,30),(56,38,43,42,33,42),(20,42,8,38,8,30)],'#f4ca79','#805133',1.2)
 i.path((13,30),[(22,19,44,20,51,30),(49,36,41,39,31,38),(22,38,14,35,13,30)],'#e48d3f')
 i.path((46,24),[(56,32,45,37,33,38),(26,39,18,36,15,33),(28,35,40,31,46,24)],'#b95a31')
 i.path((17,29),[(22,24,31,23,36,24),(32,25,25,29,22,31),(19,32,16,31,17,29)],'#ffc77b')
 for x,y in [(12,39),(18,43),(26,46),(34,46),(42,44),(50,40)]:i.line([(x,y),(x+1,y+4)],'#815030',1.2)
 return i.final()
def berries(glow=False):
 i=Icon();ink='#40523c';i.path((29,22),[(19,15,15,7,19,5),(29,5,34,10,35,18),(38,6,46,5,51,8),(49,18,43,23,35,24)],'#69a85d',ink,1.8)
 i.line([(33,22),(47,10)],'#b7d983',1.3);i.line([(30,18),(20,8)],'#c0d884',1.2)
 base='#f7bc42' if glow else '#d74661';shadow='#b9732a' if glow else '#99304e';light='#fff4a8' if glow else '#ffadad'
 for x,y,r in [(24,30,11),(42,29,10),(32,46,13)]:
  i.ellipse((x-r,y-r,x+r,y+r),base,'#67402c' if glow else '#572e47',1.8)
  i.path((x+r-2,y-r+4),[(x+r+1,y+4,x+3,y+r,x-3,y+r-1),(x-7,y+r-1,x-9,y+7,x-9,y+5),(x+1,y+8,x+6,y-1,x+r-2,y-r+4)],shadow)
  i.ellipse((x-r+4,y-r+4,x-2,y-1),light)
 return i.final()
def steak(pork=False,cooked=False):
 i=Icon();base=('#b66d40' if pork else '#9c4a31') if cooked else ('#eea4a0' if pork else '#c94d59');shade=('#803f2b' if pork else '#63332c') if cooked else ('#bd6775' if pork else '#852e46');fat='#e7c291' if cooked else '#ffe1c1';ink='#59352c' if cooked else '#64313c'
 i.path((10,22),[(17,9,34,8,47,16),(58,23,60,37,51,46),(41,56,23,58,12,49),(4,40,5,30,10,22)],base,ink,2.4)
 i.path((48,18),[(61,28,58,42,49,48),(37,58,22,57,12,49),(9,46,8,42,8,40),(22,50,42,45,48,18)],shade)
 i.path((13,22),[(20,12,34,13,44,18),(35,17,25,21,19,29),(16,33,10,29,13,22)],fat)
 if pork:
  i.path((36,30),[(42,23,47,27,46,34),(44,39,38,40,35,36),(31,33,32,32,36,30)],fat,ink,1.1)
 else:
  i.line([(19,34),(27,29),(34,28),(40,23)],fat,2)
  i.line([(28,45),(35,39),(39,39)],fat,1.8)
 if cooked:
  for x,y in [(21,28),(30,23),(37,31),(26,40)]:i.line([(x-3,y+3),(x+3,y-3)],'#6a392a',2)
 return i.final()
def artwork():
 return {'apple':apple(),'golden_apple':apple(True),'bread':bread(),'carrot':carrot(),'golden_carrot':carrot(True),'potato':potato(),'baked_potato':potato(True),'beetroot':beet(),'cookie':cookie(),'melon_slice':melon(),'pumpkin_pie':pie(),'sweet_berries':berries(),'glow_berries':berries(True),'beef':steak(),'cooked_beef':steak(cooked=True),'porkchop':steak(pork=True),'cooked_porkchop':steak(pork=True,cooked=True)}
def encode(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source!=out
 if expected_sha:assert digest(source)==expected_sha
 art=artwork();mods={};stats=[]
 assert len(art)==17 and len({encode(im) for im in art.values()})==17
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as n:
  names=set(src.namelist());nv=set(n.namelist());assert src.testzip() is None and len(names)==len(src.namelist())
  for key,im in art.items():
   path=ITEM+key+'.png';assert path in names and path in nv and path+'.mcmeta' not in names and path+'.mcmeta' not in nv
   item=json.loads(n.read('assets/minecraft/items/'+key+'.json'))
   mdl=json.loads(n.read('assets/minecraft/models/item/'+key+'.json'))
   assert item['model']=={'type':'minecraft:model','model':'minecraft:item/'+key}
   assert mdl['parent']=='minecraft:item/generated' and mdl['textures']=={'layer0':'minecraft:item/'+key}
   a=np.array(im);assert im.size==(64,64);bbox=im.getchannel('A').getbbox()
   assert bbox and min(bbox[:2])>=1 and max(bbox[2:])<=63
   coverage=float(np.mean(a[:,:,3]>127));assert .19<coverage<.65
   small=im.resize((16,16),Image.Resampling.LANCZOS);assert np.sum(np.array(small)[:,:,3]>127)>30
   mods[path]=encode(im);assert mods[path]!=src.read(path)
   stats.append({'id':key,'size':[64,64],'coverage':round(coverage,3)})
  # Enchanted apple keeps its native shared texture and glint definition intact.
  assert json.loads(n.read('assets/minecraft/models/item/enchanted_golden_apple.json'))['textures']['layer0']=='minecraft:item/golden_apple'
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL PANTRY v16 | original illustrated food';mods['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),mods.get(info.filename,src.read(info.filename)))
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names
   assert all(dst.read(k)==mods.get(k,src.read(k)) for k in names)
   assert all(dst.read(k)==src.read(k) for k in names if k not in mods)
 if preview:
  canvas=Image.new('RGB',(960,570),'#243246');d=ImageDraw.Draw(canvas);d.text((24,12),'NEKOMC CEL PANTRY v16 | original cel illustrations',fill='#f9e6c6')
  for j,(key,im) in enumerate(art.items()):
   x=24+(j%6)*155;y=42+(j//6)*170
   big=im.resize((112,112),Image.Resampling.LANCZOS);canvas.paste(big,(x,y),big)
   small=im.resize((16,16),Image.Resampling.LANCZOS);canvas.paste(small,(x+115,y+91),small)
   d.text((x,y+118),key,fill='#dce7f4')
  canvas.save(preview)
 return {'status':'PASS','food_icons':len(art),'original_art':True,'models_unchanged':True,'native_ids_preserved':True,'entries_changed':len(mods),'total_entries':len(names),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending client','icons':stats}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))

