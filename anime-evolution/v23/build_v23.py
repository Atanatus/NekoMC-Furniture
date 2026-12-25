"""NekoMC CEL CITY v23: original, restrained urban animation material art.
Rebuilds selected existing textures only; no model, blockstate, shader or world mutation.
"""
import argparse,copy,hashlib,io,json,random,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
BLOCK='assets/minecraft/textures/block/'
VEG='assets/nekomc/textures/block/vegetacion/'
HEDGE='assets/nekomc/textures/block/botanica/seto_muro.png'
ROAD='assets/nekomc/textures/block/asfalto_portuario.png'
STATE='assets/minecraft/blockstates/petrified_oak_slab.json'
def digest(path,alg='sha256'):
 h=hashlib.new(alg)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def c(rgb,d=0):return tuple(max(0,min(255,round(v+d))) for v in rgb)+(255,)
def canvas(rgb,sz=(64,64)):return Image.new('RGBA',sz,c(rgb))
def wrap_poly(im,pts,col):
 w,h=im.size;d=ImageDraw.Draw(im)
 for dx in (-w,0,w):
  for dy in (-h,0,h):d.polygon([(x+dx,y+dy) for x,y in pts],fill=col)
def wrap_line(im,pts,col,width=1):
 w,h=im.size;d=ImageDraw.Draw(im)
 for dx in (-w,0,w):
  for dy in (-h,0,h):d.line([(x+dx,y+dy) for x,y in pts],fill=col,width=width)
def smooth(rgb,seed=0,delta=4,grain=3):
 # Broad, almost flat accents: sparse low-contrast paint marks, not random pixel noise.
 im=canvas(rgb);r=random.Random(seed)
 for k in range(grain):
  x,y=r.randrange(64),r.randrange(64);w=r.randrange(9,24);h=r.randrange(3,8)
  wrap_poly(im,[(x,y),(x+w*.64,y-1),(x+w,y+2),(x+w*.82,y+h),(x+3,y+h-1)],c(rgb,delta if k%2==0 else -delta))
 return im
def stone_bricks():
 im=canvas((116,128,139));d=ImageDraw.Draw(im)
 palette=[(151,159,165),(154,162,169),(147,155,162),(156,164,170)]
 for row in range(4):
  y=row*16
  for i in range(-1,3):
   x=i*32+(16 if row%2 else 0);base=palette[(row*3+i)%4]
   d.rectangle((x+1,y+1,x+31,y+15),fill=c(base))
   d.line((x+2,y+2,x+30,y+2),fill=c(base,11))
   d.line((x+2,y+3,x+2,y+13),fill=c(base,6))
   d.line((x+3,y+14,x+31,y+14),fill=c(base,-9))
 return im
def slab(rgb,seed=0):
 im=smooth(rgb,seed,3,3);d=ImageDraw.Draw(im);d.line((0,0,63,0),fill=c(rgb,10));d.line((0,0,0,63),fill=c(rgb,7));d.line((0,63,63,63),fill=c(rgb,-8));d.line((63,0,63,63),fill=c(rgb,-6));return im
def pillar(rgb,top=False):
 im=canvas(rgb);d=ImageDraw.Draw(im)
 if top:
  d.rectangle((0,0,63,63),outline=c(rgb,-12),width=2);d.rectangle((5,5,58,58),outline=c(rgb,5),width=1)
 else:
  for x in (4,20,36,52):
   d.rectangle((x,0,x+3,63),fill=c(rgb,-13));d.line((x+4,0,x+4,63),fill=c(rgb,8))
 return im
def sandstone(rgb,cut=False,bottom=False):
 im=smooth(rgb,19 if bottom else 7,3,4)
 if cut:
  d=ImageDraw.Draw(im);d.line((0,0,63,0),fill=c(rgb,8),width=2);d.line((0,62,63,62),fill=c(rgb,-10),width=2)
 return im
def walnut():
 im=canvas((91,64,43));d=ImageDraw.Draw(im);r=random.Random(44)
 for row,base in enumerate(((101,72,49),(94,66,46),(106,76,51),(96,68,46))):
  y=row*16;d.rectangle((0,y+1,63,y+15),fill=c(base));d.line((0,y+1,63,y+1),fill=c(base,10))
  seam=0 if row%2==0 else 31
  d.line((seam,y+1,seam,y+15),fill=c(base,-18))
  for j in range(3):
   x=r.randint(0,63);yy=y+r.randint(4,12);ln=r.randint(7,21)
   wrap_line(im,[(x,yy),(x+ln*.45,yy-1),(x+ln,yy)],c(base,-9 if j%2 else 8))
 return im
def grass(rgb,seed=18):
 im=canvas(rgb);r=random.Random(seed)
 for j in range(18):
  x,y=r.randrange(64),r.randrange(64);k=r.choice((1,2,3));d=r.choice((-18,-10,10,16))
  wrap_poly(im,[(x-2,y+3),(x,y-4*k),(x+2,y+2),(x+4,y-2*k),(x+4,y+4)],c(rgb,d))
 return im
def leaves(rgb,sz=(64,64),seed=71):
 # Overlapping fan-clusters with three inked planes. Each crown texture tiles; no alpha changes.
 im=canvas(rgb,sz);w,h=sz;r=random.Random(seed)
 for j in range(max(9,(w*h)//260)):
  x,y=r.randrange(w),r.randrange(h);rad=r.randrange(7,13);d=r.choice((-13,-7,9,16))
  p=[(x-rad,y+2),(x-rad*.8,y-rad*.35),(x-rad*.35,y-rad*.79),(x+rad*.05,y-rad*.72),(x+rad*.5,y-rad),(x+rad*.92,y-rad*.36),(x+rad,y+rad*.15),(x+rad*.56,y+rad*.58),(x+rad*.08,y+rad*.52),(x-rad*.34,y+rad*.86)]
  wrap_poly(im,p,c(rgb,d));wrap_line(im,[p[0],p[1],p[2],p[3]],c(rgb,d+9),1)
  wrap_line(im,[p[6],p[7],p[8],p[9]],c(rgb,d-9),1)
 return im
def bark(rgb):
 im=canvas(rgb);r=random.Random(31);d=ImageDraw.Draw(im)
 for j in range(6):
  x=j*11+r.randint(-2,2);pts=[(x,0),(x+2,15),(x-1,32),(x+2,48),(x,64)];wrap_line(im,pts,c(rgb,-15),2);wrap_line(im,[(a+2,b) for a,b in pts],c(rgb,8),1)
 return im
def asphalt():
 rgb=(66,77,89);im=canvas(rgb);r=random.Random(33)
 for j in range(19):
  x,y=r.randrange(64),r.randrange(64);ln=r.randint(2,7)
  wrap_line(im,[(x,y),(x+ln,y+r.choice((0,1)))],c(rgb,r.choice((-4,4,6))))
 return im
def glass(src):
 a=np.asarray(src.convert('RGBA')).copy();old=a[:,:,3].copy();h,w=old.shape
 img=np.full((h,w,3),(79,105,124),dtype=np.uint8)
 for y in range(h):
  for x in range(w):
   if (x+y)%64 in range(13,17):img[y,x]=(112,137,150)
   elif (x+y)%64 in range(22,24):img[y,x]=(94,119,135)
   if old[y,x]>135:img[y,x]=(64,83,101)
 a[:,:,:3]=img;a[:,:,3]=old;return Image.fromarray(a,'RGBA')
def art(source):
 patterns={
  'stone_bricks':stone_bricks(), 'smooth_stone':slab((175,184,185),4),
  'polished_andesite':slab((142,151,157),5), 'polished_diorite':slab((200,206,203),6),
  'quartz_block_bottom':smooth((235,232,218),10,3,3),'quartz_block_side':slab((229,225,212),11),'quartz_block_top':slab((236,233,220),12),
  'quartz_pillar_side':pillar((234,231,217)),'quartz_pillar_top':pillar((235,231,218),True),
  'sandstone':sandstone((226,209,171)), 'sandstone_top':sandstone((238,222,184)),
  'sandstone_bottom':sandstone((224,207,168),bottom=True),'cut_sandstone':sandstone((222,205,163),True),
  'dark_oak_planks':walnut(),'white_concrete':smooth((239,240,235),15,2,2),
  'polished_blackstone':slab((63,69,82),13),'grass_block_top':grass((183,183,183)),
  'gray_stained_glass':glass(Image.open(io.BytesIO(source.read(BLOCK+'gray_stained_glass.png')))),
 }
 # storefront accent surfaces: chromatic hierarchy, not neon on large areas
 accents={'terracotta':(177,111,86),'green_terracotta':(98,119,75),'light_gray_terracotta':(163,140,130),'brown_terracotta':(112,82,63),'cyan_terracotta':(86,125,133),'red_terracotta':(177,85,74),'yellow_terracotta':(211,166,75),'blue_terracotta':(91,106,144),'orange_terracotta':(204,126,69)}
 for i,(name,col) in enumerate(accents.items()):patterns[name]=smooth(col,54+i,3,3)
 out={BLOCK+k+'.png':im for k,im in patterns.items()}
 out[ROAD]=asphalt();out[HEDGE]=leaves((53,104,57),(64,128),80)
 for name,col in {'leaf':(52,113,67),'leafdark':(36,76,51),'leaflight':(77,144,82)}.items():out[VEG+name+'.png']=leaves(col,seed=77)
 for name,col in {'bark':(102,79,54),'barkdark':(72,57,41),'barklight':(139,113,76)}.items():out[VEG+name+'.png']=bark(col)
 out[VEG+'vege_mat_cesped_corto.png']=grass((120,151,74),23)
 return out
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def apply(source,native,out,expected_sha=None,preview=None,compare=None):
 source,native,out=map(Path,(source,native,out));assert source.resolve()!=out.resolve() and not out.exists()
 if expected_sha:assert digest(source)==expected_sha
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as nat:
  names=set(src.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None
  artmap=art(src);repl={};checks=[]
  for key,im in artmap.items():
   assert key in names and (not key.startswith('assets/minecraft/') or key in nat.namelist())
   prev=Image.open(io.BytesIO(src.read(key))).convert('RGBA');orig=np.asarray(prev);arr=np.asarray(im)
   assert im.width%16==0 and im.height%16==0 and im.width<=128 and im.height<=128
   if key.endswith('gray_stained_glass.png'):assert np.array_equal(arr[:,:,3],orig[:,:,3])
   else:assert np.all(arr[:,:,3]==255) and np.all(orig[:,:,3]==255)
   if key.endswith('grass_block_top.png'):assert np.array_equal(arr[:,:,0],arr[:,:,1]) and np.array_equal(arr[:,:,1],arr[:,:,2])
   assert key+'.mcmeta' not in names,'animated texture not permitted'
   repl[key]=png(im);assert repl[key]!=src.read(key)
   checks.append({'name':key,'old_size':list(prev.size),'new_size':list(im.size),'alpha_preserved':True,'original_art':True})
  assert json.loads(src.read(STATE))['variants']['type=double,waterlogged=false']['model']=='nekomc:block/asfalto_portuario'
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL CITY v23 | painted urban materials and foliage';repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),repl.get(info.filename) if info.filename in repl else src.read(info.filename))
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names
   assert all(dst.read(k)==src.read(k) for k in names if k not in repl)
   assert all(dst.read(k)==v for k,v in repl.items())
   assert dst.read(STATE)==src.read(STATE)
  if preview:
   cols=6;tile=144;rows=(len(artmap)+cols-1)//cols
   sheet=Image.new('RGB',(cols*tile,rows*158+42),'#25313d');d=ImageDraw.Draw(sheet);d.text((14,12),'NEKOMC CEL CITY v23 | original urban animation surfaces',fill='white')
   for i,(key,im) in enumerate(artmap.items()):
    x=(i%cols)*tile+8;y=(i//cols)*158+36
    sheet.paste(im.resize((128,128),Image.Resampling.NEAREST),(x,y),im.resize((128,128),Image.Resampling.NEAREST))
    d.text((x,y+132),key.rsplit('/',1)[1][:-4],fill='white')
   sheet.save(preview)
  if compare:
   focus=[BLOCK+'quartz_block_bottom.png',BLOCK+'stone_bricks.png',ROAD,BLOCK+'grass_block_top.png',VEG+'leaf.png',HEDGE]
   sheet=Image.new('RGB',(768,6*144),'#23323d');d=ImageDraw.Draw(sheet)
   for i,key in enumerate(focus):
    y=i*144
    for j,im in enumerate((Image.open(io.BytesIO(src.read(key))).convert('RGBA'),artmap[key])):
     big=im.resize((128,128),Image.Resampling.NEAREST);sheet.paste(big,(j*144,y),big)
    d.text((300,y+30),key.rsplit('/',1)[1],fill='white');d.text((300,y+48),'Before / v23 original',fill='white')
   sheet.save(compare)
 return {'status':'PASS','original_textures':len(artmap),'native_textures':sum(k.startswith('assets/minecraft/') for k in artmap),'custom_textures':sum(k.startswith('assets/nekomc/') for k in artmap),'total_entries':len(names),'entries_changed':len(repl),'native_models_changed':0,'blockstates_changed':0,'road_binding_preserved':True,'glass_alpha_exact':True,'grass_tint_neutral':True,'world_changes':0,'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending client','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--compare',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview,a.compare);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}))

