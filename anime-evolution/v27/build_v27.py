"""Original CEL MINERAL vector-painted icon family. Local client used only for path/model validation."""
from pathlib import Path
import argparse,copy,hashlib,io,json,zipfile
from PIL import Image,ImageDraw,ImageFont
NAMES='coal charcoal raw_iron raw_copper raw_gold iron_ingot copper_ingot gold_ingot netherite_ingot iron_nugget gold_nugget copper_nugget diamond emerald lapis_lazuli redstone quartz amethyst_shard netherite_scrap glowstone_dust prismarine_shard prismarine_crystals flint echo_shard'.split()
P='assets/minecraft/'
def sha(p,algorithm='sha256'):
 h=hashlib.new(algorithm)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
class Icon:
 def __init__(self):self.im=Image.new('RGBA',(192,192));self.d=ImageDraw.Draw(self.im)
 def poly(self,pts,col,outline=None,width=1):
  pts=[(round(x*3),round(y*3)) for x,y in pts];self.d.polygon(pts,fill=col)
  if outline:self.d.line(pts+[pts[0]],fill=outline,width=round(width*3),joint='curve')
 def line(self,pts,col,w=1):
  self.d.line([(round(x*3),round(y*3)) for x,y in pts],fill=col,width=round(w*3),joint='curve')
 def end(self):
  im=self.im.resize((64,64),Image.Resampling.LANCZOS)
  im.putalpha(im.getchannel('A').point(lambda a:255 if a>=128 else 0))
  return im
# palettes: contour, shadow, base, bright plane, specular
PALETTES={
 'coal':('#20242d','#333b48','#515c69','#87919b','#c4cbd0'),
 'char':('#392921','#4a3834','#73564a','#ab8370','#d3ac88'),
 'iron':('#454853','#77818f','#b4c0c6','#e4e9e9','#fff8e9'),
 'copper':('#61332d','#a74e38','#d78058','#efab7d','#ffe0ac'),
 'gold':('#684126','#ae6d2e','#e3ac48','#ffda7c','#fff0b4'),
 'nether':('#352d37','#51434e','#82707a','#ac99a0','#d4c3bf'),
 'diamond':('#234c67','#377eaa','#64c7d9','#adefee','#edffff'),
 'emerald':('#184a42','#1c856a','#4aba86','#9bf0b7','#e7ffd1'),
 'lapis':('#28365e','#344f8f','#557cce','#a0b7f4','#e2c481'),
 'red':('#652631','#a82e42','#e54b57','#f98876','#ffd2a1'),
 'quartz':('#686272','#a9a0a9','#ddd4c9','#f7eee2','#fffdf4'),
 'amethyst':('#463457','#81579f','#a881d1','#dac0f5','#fff1ff'),
 'glow':('#7a4930','#ba763b','#efb55b','#ffdc88','#fff5c3'),
 'prism':('#285457','#3f8583','#79c7ba','#b9efda','#efffba'),
 'echo':('#1c3745','#2a5b74','#329a9d','#73d0bc','#d5ffd9'),
 'flint':('#313d47','#596773','#8d9ba4','#c2ccd0','#e4e5e3')}
def rock(i,p,shape,planes,mark=True):
 o,s,b,h,l=p;i.poly(shape,b,o,2)
 for pts,c in planes:i.poly(pts,[s,b,h,l][c])
 i.line(shape+[shape[0]],o,2)
 if mark:i.line([shape[0],shape[1]],l,1.5)
def ingot(i,p,variant):
 o,s,b,h,l=p
 a=[(7,38),(19,14),(48,7),(58,23),(54,43),(26,57),(8,52)]
 i.poly(a,b,o,2.4)
 i.poly([(7,38),(25,42),(58,23),(54,43),(26,57),(8,52)],s)
 i.poly([(7,38),(19,14),(48,7),(58,23),(25,42)],h)
 i.poly([(12,36),(21,19),(46,12),(52,22),(25,37)],b)
 i.poly([(8,39),(25,43),(26,54),(11,50)],b)
 i.line([(19,14),(48,7),(58,23)],o,2)
 i.line([(22,17),(45,11)],l,2)
 i.line([(13,36),(25,40),(54,24)],l,1.5)
 if variant=='nether':i.line([(29,21),(40,18),(43,23),(34,30)],s,2)
def nugget(i,p,variant):
 o,s,b,h,l=p
 shapes={'iron':[(11,21),(31,12),(47,19),(55,37),(39,53),(20,48),(9,35)],
 'gold':[(9,31),(20,14),(39,10),(53,26),(52,43),(34,55),(16,47)],
 'copper':[(9,24),(24,10),(41,15),(55,32),(48,49),(28,54),(12,44)]}
 a=shapes[variant];c=(31,31)
 i.poly(a,b,o,2.4)
 i.poly([a[0],a[1],a[2],c],h);i.poly([c,a[2],a[3],a[4]],b);i.poly([a[-1],c,a[4],a[5],a[6]],s)
 i.line(a+[a[0]],o,2);i.line([a[0],a[1],a[2]],l,1.8)
 i.line([(23,26),(30,22)],l,2)
def raw(i,p,variant):
 # Broad mineral matrix with three exposed ore faces; distinct placement and color.
 o,s,b,h,l=p
 matrix=[(6,37),(11,20),(26,10),(47,13),(58,29),(53,47),(37,57),(16,53)]
 i.poly(matrix,'#797782','#454450',2)
 i.poly([(6,37),(23,33),(37,57),(16,53)],'#53535f');i.poly([(11,20),(26,10),(47,13),(29,25)],'#aba5a2')
 specs={
 'iron':[([(10,25),(22,18),(32,24),(27,38),(13,42)],(22,28)), ([(31,15),(45,17),(52,29),(40,36),(29,27)],(40,24)), ([(26,40),(40,33),(51,39),(43,51),(31,55)],(39,44))],
 'copper':[([(13,18),(25,14),(35,25),(26,36),(12,32)],(24,25)), ([(34,18),(48,20),(55,34),(44,41),(32,34)],(44,30)), ([(13,37),(29,32),(41,47),(30,55),(15,49)],(27,42))],
 'gold':[([(8,30),(19,19),(33,22),(36,34),(20,43)],(22,29)), ([(33,15),(45,16),(55,27),(47,39),(34,34)],(43,27)), ([(26,42),(42,37),(50,45),(39,53),(25,54)],(38,46))]}
 for a,c in specs[variant]:
  i.poly(a,b,o,1.7);i.poly([a[0],a[1],a[2],c],h);i.poly([c,a[2],a[3],a[-1]],s);i.line([a[0],a[1],a[2]],l,1.4)
 i.line(matrix+[matrix[0]],'#454450',2)
def gem(i,p,which):
 o,s,b,h,l=p
 # Cut silhouettes and different table dimensions.
 if which=='diamond':a=[(8,24),(19,12),(44,12),(57,24),(32,57)];t=[(21,24),(25,17),(39,17),(44,24),(32,42)]
 elif which=='emerald':a=[(20,7),(44,7),(54,18),(54,46),(44,57),(20,57),(10,46),(10,18)];t=[(24,17),(40,17),(44,23),(44,41),(40,47),(24,47),(20,41),(20,23)]
 else:a=[(13,15),(35,7),(53,18),(58,37),(42,55),(22,53),(7,34)];t=[(20,22),(35,16),(45,25),(46,35),(36,44),(23,42),(17,31)]
 i.poly(a,b,o,2.5)
 for j in range(len(a)):
  k=(j+1)%len(a);i.poly([a[j],a[k],t[k],t[j]],[h,l,b,s,s,b,h,h][j])
 i.poly(t,h,o,1.2);i.poly([t[0],t[1],t[2],t[-1]],l);i.line(a+[a[0]],o,2)
 if which=='lapis':
  i.poly([(25,31),(30,27),(32,30),(29,35)],l);i.poly([(42,37),(46,36),(45,41)],l)
def shard(i,p,which):
 o,s,b,h,l=p
 variants={
 'quartz':[(11,48),(17,24),(39,6),(52,15),(54,37),(36,56),(21,58)],
 'amethyst':[(9,47),(17,26),(38,6),(54,12),(56,30),(37,55),(23,59)],
 'prism':[(8,51),(18,27),(43,5),(54,19),(51,35),(31,57),(18,59)],
 'echo':[(8,45),(20,24),(48,7),(55,18),(44,38),(34,57),(17,55)]}
 a=variants[which];core=(31,37);i.poly(a,b,o,2)
 i.poly([a[0],a[1],a[2],core,a[-1]],h)
 i.poly([a[2],a[3],a[4],core],b);i.poly([core,a[4],a[5],a[6]],s)
 i.line([a[1],a[2],a[3]],l,2);i.line([a[2],core,a[5]],o,1.3);i.line(a+[a[0]],o,2)
 if which in ('amethyst','echo'):
  i.line([(24,30),(35,20),(38,18)],l,1.5)
def cluster(i,p,which):
 o,s,b,h,l=p
 # Powder heaps use angular, separated silhouette lobes, not random noise.
 a=[(7,42),(11,29),(21,27),(23,17),(33,11),(42,19),(51,20),(58,35),(54,49),(42,55),(20,54),(9,49)]
 i.poly(a,b,o,2)
 i.poly([(11,29),(21,27),(23,17),(33,11),(42,19),(37,33),(20,40)],h)
 i.poly([(20,40),(37,33),(51,20),(58,35),(54,49),(42,55)],s)
 for x,y in ([(20,28),(31,21),(42,28),(28,42),(43,45),(14,43)] if which=='red' else [(15,34),(27,23),(41,24),(36,38),(22,46),(48,41)]):
  i.poly([(x-4,y),(x,y-4),(x+5,y-1),(x+3,y+4)],h,o,1);i.line([(x-3,y),(x,y-3)],l,1)
 i.line(a+[a[0]],o,2)
def prism_crystals(i):
 p=PALETTES['prism'];o,s,b,h,l=p
 for a,c in [
  ([(7,47),(8,25),(16,15),(26,28),(25,48),(17,55)],(17,34)),
  ([(24,47),(24,13),(34,6),(44,18),(43,45),(34,57)],(34,30)),
  ([(41,48),(43,29),(51,20),(58,33),(56,49),(47,56)],(49,39))]:
  i.poly(a,b,o,2);i.poly([a[0],a[1],a[2],c,a[-1]],h);i.poly([c,a[2],a[3],a[4],a[-1]],s);i.line(a+[a[0]],o,2);i.line([a[1],a[2]],l,1.6)
def render(n):
 i=Icon()
 if n.startswith('raw_'):raw(i,PALETTES[n[4:]],n[4:])
 elif n.endswith('_ingot'):v=n[:-6];v='nether' if v=='netherite' else v;ingot(i,PALETTES[v],v)
 elif n.endswith('_nugget'):v=n[:-7];nugget(i,PALETTES[v],v)
 elif n in ('diamond','emerald','lapis_lazuli'):v={'lapis_lazuli':'lapis'}.get(n,n);gem(i,PALETTES[v],v)
 elif n in ('quartz','amethyst_shard','prismarine_shard','echo_shard'):v={'amethyst_shard':'amethyst','prismarine_shard':'prism','echo_shard':'echo'}.get(n,n);shard(i,PALETTES[v],v)
 elif n in ('redstone','glowstone_dust'):v='red' if n=='redstone' else 'glow';cluster(i,PALETTES[v],v)
 elif n=='prismarine_crystals':prism_crystals(i)
 elif n=='coal':
  a=[(7,32),(15,17),(35,9),(52,19),(58,39),(43,54),(21,55),(8,44)];rock(i,PALETTES['coal'],a,[([a[0],a[1],a[2],(31,28)],2),([(31,28),a[2],a[3],a[4]],1),([(31,28),a[4],a[5],a[6]],0),([a[0],(31,28),a[6],a[7]],1)])
 elif n=='charcoal':
  a=[(9,43),(12,20),(28,9),(52,13),(56,32),(43,55),(20,57)];rock(i,PALETTES['char'],a,[([a[0],a[1],a[2],(22,36)],2),([a[2],a[3],a[4],(39,29)],1),([(22,36),(39,29),a[4],a[5],a[6]],0)])
  i.line([(17,24),(32,20),(44,21)],'#483631',2);i.line([(19,38),(31,33),(43,36)],'#c09272',2)
 elif n=='flint':
  a=[(8,42),(14,21),(32,7),(55,24),(43,44),(21,58)];rock(i,PALETTES['flint'],a,[([a[0],a[1],a[2],(29,31)],2),([(29,31),a[2],a[3]],1),([(29,31),a[3],a[4],a[5]],0)])
  i.line([(16,31),(29,31),(37,18)],'#dce4e5',1.5)
 elif n=='netherite_scrap':
  a=[(8,27),(23,12),(46,9),(56,23),(50,43),(32,54),(13,48)];rock(i,PALETTES['nether'],a,[([a[0],a[1],a[2],(26,30)],2),([(26,30),a[2],a[3],a[4]],1),([(26,30),a[4],a[5],a[6]],0)])
  i.poly([(18,28),(28,18),(36,23),(31,31)],'#c29476','#493640',1);i.poly([(28,39),(41,31),(43,40),(34,46)],'#ba8e75','#493640',1)
 else:raise ValueError(n)
 return i.end()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def preview_art(images,path):
 cols=6;rows=4;cellw=180;cellh=135;sheet=Image.new('RGB',(cols*cellw,rows*cellh+44),'#202834');d=ImageDraw.Draw(sheet)
 try:font=ImageFont.truetype('DejaVuSans.ttf',14);title=ImageFont.truetype('DejaVuSans.ttf',22)
 except OSError:font=ImageFont.load_default();title=font
 d.text((18,12),'NEKOMC / CEL MINERAL v27 - original resource icon family',font=title,fill='#e8f4eb')
 for j,(n,im) in enumerate(images.items()):
  x=(j%cols)*cellw;y=(j//cols)*cellh+44
  d.rounded_rectangle((x+4,y+4,x+cellw-5,y+cellh-5),8,fill='#3c4855',outline='#687482')
  for k,col in enumerate(('white','#101722')):
   dx=x+9+k*77;d.rectangle((dx,y+9,dx+65,y+74),fill=col)
   sheet.paste(im,(dx+1,y+10),im)
  small=im.resize((16,16),Image.Resampling.LANCZOS);sheet.paste(small,(x+149,y+82),small)
  d.text((x+9,y+90),n.replace('_',' '),font=font,fill='#e8f4eb')
 sheet.save(path)
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out))
 assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert sha(source)==expected_sha
 images={n:render(n) for n in NAMES}
 assert len(set(png(im) for im in images.values()))==24
 overlay={P+'textures/item/'+n+'.png':png(im) for n,im in images.items()}
 stats={}
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as nat:
  names=set(s.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  for n,im in images.items():
   t=P+'textures/item/'+n+'.png';m=P+'models/item/'+n+'.json';definition=P+'items/'+n+'.json'
   assert t in names and t in nat.namelist()
   assert t+'.mcmeta' not in names and t+'.mcmeta' not in nat.namelist()
   model=json.loads(s.read(m) if m in names else nat.read(m));item=json.loads(s.read(definition) if definition in names else nat.read(definition))
   assert model=={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/'+n}},n
   assert item=={'model':{'type':'minecraft:model','model':'minecraft:item/'+n}},n
   a=im.getchannel('A');bb=a.getbbox();assert set(a.getdata())=={0,255} and im.size==(64,64) and bb[0]>=3 and bb[1]>=3 and bb[2]<=61 and bb[3]<=62
   size=sum(x==255 for x in a.getdata());assert 650<size<3000
   # Compare PNG bytes, and decoded RGBA when same dimensions, never copy native art.
   assert overlay[t]!=nat.read(t) and overlay[t]!=s.read(t)
   for other in (nat.read(t),s.read(t)):
    old=Image.open(io.BytesIO(other)).convert('RGBA');assert old.size!=im.size or old.tobytes()!=im.tobytes()
   stats[n]={'bbox':bb,'opaque_pixels':size,'alpha_binary':True,'model':'item/generated','png_sha256':hashlib.sha256(overlay[t]).hexdigest()}
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL MINERAL v27 | 24 original mineral icons and cumulative CEL ATLAS'
  replacements=overlay|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),replacements.get(info.filename,s.read(info.filename)))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names
   changes={n for n in names if z.read(n)!=s.read(n)};assert changes==set(replacements)
   assert all(z.read(n)==data for n,data in replacements.items())
 if preview:preview_art(images,preview)
 return {'status':'PASS_OFFLINE','version':27,'mineral_icons':24,'png_size':[64,64],'original_generated_shapes':True,'binary_alpha':24,'native_generated_models_verified':24,'entries_preserved':len(names),'changed_entries':25,'other_entries_unchanged':len(names)-25,'models_changed':0,'states_changed':0,'atlas_changed':0,'world_changes':0,'source_sha256':sha(source),'pack_sha256':sha(out),'pack_sha1':sha(out,'sha1'),'icon_stats':stats,'runtime_validation':'pending Minecraft'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='icon_stats'}))


