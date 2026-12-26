"""CEL BLOOM v32: original cutout botanical sprites; no native pixel reuse."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,copy,hashlib,io,json,math,zipfile,collections
P='assets/minecraft/'
NAMES='dandelion poppy blue_orchid allium azure_bluet red_tulip orange_tulip white_tulip pink_tulip oxeye_daisy cornflower lily_of_the_valley wither_rose torchflower'.split()
LEGACY=set(NAMES)-{'azure_bluet','wither_rose','torchflower'}
COLORS={'dandelion':('#8b591e','#d49b24','#f5d446','#fff1a0'),'poppy':('#762c39','#be3849','#f06a62','#ffac8c'),'blue_orchid':('#325473','#397ba6','#7bc1db','#d4f1ef'),'allium':('#5a4379','#9970b3','#c1a8da','#e8d6f1'),'azure_bluet':('#74808a','#bccad0','#f4f1dd','#fffbed'),'red_tulip':('#7a303e','#b4404a','#ef666b','#ffad9a'),'orange_tulip':('#8d4b28','#d67932','#f5ad4a','#ffe2a1'),'white_tulip':('#78838a','#c3cdd0','#f4f3df','#fffdee'),'pink_tulip':('#864b6b','#c26d99','#e9a1bc','#ffe0e4'),'oxeye_daisy':('#78888a','#c5cfd0','#f2f1e2','#fffef4'),'cornflower':('#35467d','#5773b8','#819cdd','#c2cdf3'),'lily_of_the_valley':('#748887','#b8c9c4','#f2f3df','#fffef7'),'wither_rose':('#272b38','#434354','#6c6379','#9893a3'),'torchflower':('#8c3d37','#d86a40','#f3b64c','#fff0a1')}
HEIGHTS=dict(zip(NAMES,[36,43,50,53,42,49,46,49,45,52,48,50,48,56]))
class Plant:
 def __init__(self,n):self.im=Image.new('RGBA',(64,64));self.d=ImageDraw.Draw(self.im);self.o,self.s,self.b,self.h=COLORS[n];self.dark='#254c42';self.leaf='#508c57';self.light='#8db76c'
 def poly(self,p,c,o=None,w=1):
  p=[(round(x),round(y)) for x,y in p];self.d.polygon(p,fill=c)
  if o:self.d.line(p+[p[0]],fill=o,width=w,joint='curve')
 def line(self,p,c,w):self.d.line(p,fill=c,width=w,joint='curve')
 def stem(self,p):self.line(p,self.dark,6);self.line([(x-1,y) for x,y in p],self.leaf,3)
 def leaf_at(self,a,b,wide=6):
  x,y=a;X,Y=b;dx=X-x;dy=Y-y;L=math.hypot(dx,dy);px=-dy/L*wide;py=dx/L*wide;mid=(x+dx*.44,y+dy*.44)
  self.poly([a,(mid[0]+px,mid[1]+py),b,(mid[0]-px*.8,mid[1]-py*.8)],self.leaf,self.dark,2)
  self.poly([a,(mid[0]+px*.7,mid[1]+py*.7),b,mid],self.light);self.line([a,mid,b],self.dark,1)
 def oval(self,x,y,rx,ry,c,o=None,w=1):self.d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c,outline=o,width=w)
 def petals(self,x,y,r,n=5,pointed=False,phase=-math.pi/2):
  for i in range(n):
   t=phase+i*math.tau/n;ux,uy=math.cos(t),math.sin(t);vx,vy=-uy,ux
   def k(a,b):return x+ux*a+vx*b,y+uy*a+vy*b
   w=r*.43 if n<9 else r*.26
   q=[k(0,-2),k(r*.44,-w),k(r*.83,-w*.82),k(r,0) if pointed else k(r*.98,-w*.3),k(r,w*.32),k(r*.76,w*.9),k(r*.35,w*.8),k(0,2)]
   self.poly(q,self.b,self.o,1);self.poly([k(0,0),k(r*.44,w*.67),k(r*.78,w*.65),k(r*.86,w*.25)],self.s);self.line([k(r*.55,-w*.54),k(r*.83,-w*.35)],self.h,2)
 def disk(self,x,y,r,base='#e4b943',light='#fff0a4',outline='#895b28'):
  self.oval(x,y,r,r,base,outline,1);self.oval(x-1,y-1,max(1,r*.48),max(1,r*.4),light)
 def finish(self,n):
  box=self.im.getbbox();crop=self.im.crop(box);h=HEIGHTS[n];w=min(48,max(22,round(crop.width*h/crop.height)))
  crop=crop.resize((w,h),Image.Resampling.NEAREST);out=Image.new('RGBA',(64,64));out.paste(crop,((64-w)//2,64-h));return out

def render(n):
 p=Plant(n)
 if n in ('dandelion','poppy','allium','oxeye_daisy','cornflower','wither_rose'):
  x,y=(32,19) if n!='dandelion' else (32,25)
  p.stem([(32,63),(30,48),(34,33),(x,y+3)])
  if n=='dandelion':
   p.leaf_at((32,59),(12,44),7);p.leaf_at((31,57),(50,44),7);p.petals(x,y,15,12,True);p.disk(x,y,6,'#cf8e23','#fff1a0','#895b28')
  elif n=='poppy':
   p.leaf_at((30,46),(12,36),7);p.leaf_at((32,54),(51,45),6);p.petals(x,y,16,5);p.disk(x,y,6,'#4e3349','#b99175','#382d3a')
  elif n=='allium':
   p.leaf_at((30,46),(18,26),5);p.leaf_at((31,57),(45,32),5);p.oval(x,y,15,14,p.s,p.o,2)
   for xx,yy in [(24,12),(34,10),(41,17),(25,23),(34,24),(31,16),(40,25)]:p.petals(xx,yy,5,5,True);p.oval(xx,yy,1,1,p.h)
  elif n=='oxeye_daisy':
   p.leaf_at((31,48),(16,37),5);p.leaf_at((32,58),(43,45),5);p.petals(x,y,16,10);p.disk(x,y,7,'#e5b134','#fff0a4','#8d672a')
  elif n=='cornflower':
   p.leaf_at((31,52),(15,39),4);p.leaf_at((32,56),(47,35),4);p.petals(x,y,15,9,True);p.disk(x,y,4,'#5965a6','#a5b7df','#394c76')
  else:
   p.dark='#30333a';p.leaf='#535552';p.light='#77766a';p.stem([(32,63),(30,47),(34,32),(32,22)]);p.leaf_at((30,47),(12,34),7);p.leaf_at((31,55),(49,45),6);p.petals(x,y,16,7,True);p.disk(x,y,5,'#272b38','#867783','#222331')
 elif n.endswith('tulip'):
  p.stem([(32,63),(31,46),(33,29),(32,23)]);p.leaf_at((32,59),(14,27),8);p.leaf_at((32,55),(49,31),7)
  p.poly([(16,11),(23,16),(32,8),(41,16),(48,11),(46,27),(40,35),(32,39),(23,34),(18,26)],p.s,p.o,2)
  p.poly([(17,12),(25,19),(31,15),(35,33),(31,37),(23,32),(19,25)],p.b,p.o,1)
  p.poly([(33,15),(40,18),(47,12),(44,27),(38,34),(35,34)],p.b,p.o,1);p.line([(21,18),(25,24),(29,27)],p.h,2);p.line([(42,19),(39,25)],p.h,2)
 elif n=='azure_bluet':
  p.stem([(32,63),(32,44),(23,26)]);p.stem([(32,46),(45,31)]);p.leaf_at((32,57),(14,43),6);p.leaf_at((32,52),(50,42),5)
  for x,y,r in [(21,20,11),(44,25,10),(31,40,9)]:p.petals(x,y,r,4);p.disk(x,y,3,'#e8c85b','#fff7a4','#9c8038')
 elif n=='blue_orchid':
  p.stem([(32,63),(30,45),(35,30),(32,20)]);p.leaf_at((32,58),(11,34),8);p.leaf_at((31,53),(51,39),7)
  for x,y,r in [(19,21,11),(43,17,13),(31,34,10)]:
   p.petals(x,y,r,5,False);p.poly([(x-5,y+2),(x,y+8),(x+6,y+2),(x+1,y-2)],p.h,p.o,1);p.oval(x,y,2,2,'#eac46d')
 elif n=='lily_of_the_valley':
  p.stem([(32,63),(35,41),(35,18),(24,9)]);p.leaf_at((32,59),(13,22),8);p.leaf_at((34,56),(52,24),7)
  for x,y,j in [(24,13,0),(39,23,1),(24,35,0),(41,39,1)]:
   p.line([(35,y-5),(x,y-4),(x,y)],p.dark,3);p.poly([(x-4,y),(x+4,y),(x+6,y+9),(x+3,y+12),(x,y+10),(x-3,y+12),(x-6,y+9)],p.b,p.o,1);p.poly([(x+2,y+2),(x+5,y+9),(x,y+10)],p.s);p.line([(x-3,y+3),(x-3,y+7)],p.h,2)
 elif n=='torchflower':
  p.stem([(32,63),(31,45),(32,22)]);p.leaf_at((31,58),(9,35),8);p.leaf_at((32,55),(54,31),8);p.leaf_at((32,44),(16,25),5)
  for y,w in [(28,13),(21,11),(14,8)]:
   p.poly([(32-w,y-5),(32-w+3,y+6),(32,y+12),(32+w-3,y+6),(32+w,y-5),(32,y+1)],p.s,p.o,2);p.poly([(32-w+2,y-3),(32,y+4),(32+w-2,y-3),(32,y+9)],p.b);p.line([(32-w+3,y),(32,y+5)],p.h,2)
  p.poly([(26,12),(32,2),(38,12),(32,19)],p.h,p.o,1)
 else:raise ValueError(n)
 return p.finish(n)
def digest(path,algorithm='sha256'):
 h=hashlib.new(algorithm)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def connected(im):
 a=im.getchannel('A');cells={(x,y) for y in range(64) for x in range(64) if a.getpixel((x,y))};q=collections.deque([next(iter(cells))]);seen=set(q)
 while q:
  x,y=q.popleft()
  for dx in (-1,0,1):
   for dy in (-1,0,1):
    z=(x+dx,y+dy)
    if z in cells and z not in seen:seen.add(z);q.append(z)
 return len(seen),len(cells)
def preview_art(images,path):
 im=Image.new('RGB',(960,798),'#273641');d=ImageDraw.Draw(im)
 try:f=ImageFont.truetype('DejaVuSans.ttf',14);title=ImageFont.truetype('DejaVuSans.ttf',22)
 except OSError:f=title=ImageFont.load_default()
 d.text((14,10),'NEKOMC / CEL BLOOM v32 - botanical cutouts',font=title,fill='white')
 for j,(n,p) in enumerate(images.items()):
  x=j%4*240+5;y=j//4*185+42;d.rounded_rectangle((x,y,x+228,y+177),8,fill='#435561')
  d.text((x+10,y+9),n.replace('_',' '),font=f,fill='white')
  for k,c in enumerate(('#b6cba3','#344d4a')):
   xx=x+10+k*100;d.rectangle((xx,y+34,xx+88,y+128),fill=c);p2=p.resize((88,88),Image.Resampling.NEAREST);im.paste(p2,(xx,y+40),p2)
  for k in range(3):
   q=p.resize((16,16),Image.Resampling.NEAREST);im.paste(q,(x+16+k*28,y+142),q)
  d.text((x+116,y+143),'16 px / cutout',font=f,fill='white')
 im.save(path)
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha
 images={n:render(n) for n in NAMES};overlay={P+'textures/block/'+n+'.png':png(im) for n,im in images.items()};checks=[]
 assert len(set(overlay.values()))==14
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as nat:
  names=set(s.namelist());nn=set(nat.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  def eff(k):return json.loads(s.read(k) if k in names else nat.read(k))
  refs=[]
  for k in names:
   if k.startswith('assets/nekomc/models/') and k.endswith('.json'):
    for t in json.loads(s.read(k)).get('textures',{}).values():
     if isinstance(t,str) and t.removeprefix('minecraft:').removeprefix('block/') in NAMES:refs.append(k)
  assert not refs,refs
  for n,im in images.items():
   k=P+'textures/block/'+n+'.png';assert k in names and k in nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');orig=Image.open(io.BytesIO(nat.read(k)))
   alpha=im.getchannel('A');bb=alpha.getbbox();vis,total=connected(im);assert im.size==(64,64) and old.size==(64,64) and orig.size==(16,16) and set(alpha.get_flattened_data())=={0,255} and bb[3]==64 and vis==total,(n,vis,total,bb)
   assert total>=300 and total<=2200 and 24<=bb[2]-bb[0]<=48 and bb[0]>=8 and bb[2]<=56
   sm=im.resize((16,16),Image.Resampling.NEAREST).getchannel('A');assert sum(a==255 for a in sm.get_flattened_data())>=18
   assert eff(k+'.mcmeta')=={'texture':{'mipmap_strategy':'strict_cutout'}}
   assert eff(P+'models/block/'+n+'.json')=={'parent':'minecraft:block/cross','textures':{'cross':'minecraft:block/'+n}}
   assert eff(P+'models/block/potted_'+n+'.json')=={'parent':'minecraft:block/flower_pot_cross','textures':{'plant':'minecraft:block/'+n}}
   assert eff(P+'models/item/'+n+'.json')=={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:block/'+n}}
   assert eff(P+'items/'+n+'.json')=={'model':{'type':'minecraft:model','model':'minecraft:item/'+n}}
   for m,ref in [('cross','#cross'),('flower_pot_cross','#plant')]:
    faces=[f for e in eff(P+'models/block/'+m+'.json')['elements'] for f in e['faces'].values() if f['texture']==ref];assert len(faces)==4 and all(f['uv']==[0,0,16,16] and 'tintindex' not in f for f in faces)
   for state in [n,'potted_'+n]:assert eff(P+'blockstates/'+state+'.json')['variants']['']['model']=='minecraft:block/'+state
   assert overlay[k]!=s.read(k) and overlay[k]!=nat.read(k)
   prevlevels=len(set(old.getchannel('A').get_flattened_data()));assert (prevlevels>2)==(n in LEGACY)
   checks.append({'name':k,'size':[64,64],'bbox':bb,'opaque_pixels':total,'connected_alpha':True,'previous_alpha_levels':prevlevels,'alpha_binary':True,'model':'cross + flower_pot_cross + item/generated','tint':False,'mipmap_strategy':'strict_cutout','animation':False,'sha256':hashlib.sha256(overlay[k]).hexdigest()})
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL BLOOM v32 | 14 botanical cutouts and cumulative stadium assets';repl=overlay|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview:preview_art(images,preview)
 return {'status':'PASS_OFFLINE','version':32,'flowers':14,'legacy_v07_cutout_revisions':11,'new_original_sprites':3,'binary_alpha':14,'native_cross_potted_item_verified':14,'custom_model_texture_references':0,'native_models_changed':0,'blockstates_changed':0,'atlas_changed':0,'mipmap_metadata_changed':0,'total_entries':len(names),'changed_entries':15,'other_entries_unchanged':len(names)-15,'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft','checks':checks}
def write_overlay(path):
 with zipfile.ZipFile(path,'x') as z:
  for n in sorted(NAMES):
   k=P+'textures/block/'+n+'.png';i=zipfile.ZipInfo(k,(2026,12,26,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,png(render(n)))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args();q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}));
 if a.overlay:write_overlay(a.overlay)
