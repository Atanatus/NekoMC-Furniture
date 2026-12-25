"""CEL ARCHITECTURE: original opaque seamless urban material tiles, no native bitmap copying."""
from pathlib import Path
import argparse,copy,hashlib,io,json,random,zipfile
from PIL import Image,ImageDraw,ImageFont
BLOCK='assets/minecraft/textures/block/'
WOODS={
 'oak_planks':(184,143,93),'spruce_planks':(112,82,56),'birch_planks':(211,194,144),
 'jungle_planks':(171,113,83),'acacia_planks':(188,108,66),'mangrove_planks':(139,65,56),
 'cherry_planks':(230,176,168),'crimson_planks':(128,62,85),'warped_planks':(52,119,117),
 'bamboo_planks':(205,186,101),'bamboo_mosaic':(199,180,92)}
# base, width/height of masonry units, mortar RGB, palette variability
MASONRY={
 'bricks':((156,84,66),32,16,(113,105,98),12),
 'mud_bricks':((150,115,77),32,16,(112,85,58),9),
 'deepslate_bricks':((65,71,79),32,16,(39,44,52),6),
 'deepslate_tiles':((55,61,72),16,16,(28,33,43),5),
 'polished_blackstone_bricks':((53,47,63),32,16,(31,29,39),7),
 'nether_bricks':((63,36,47),32,16,(42,25,34),6),
 'red_nether_bricks':((104,39,46),32,16,(66,27,34),7),
 'tuff_bricks':((101,109,92),32,16,(69,79,65),8),
 'end_stone_bricks':((215,210,164),32,16,(158,156,120),9),
 'prismarine_bricks':((104,174,163),32,32,(53,117,112),10),
 'quartz_bricks':((225,222,215),32,16,(183,183,181),5)}
POLISHED={'polished_granite':(163,116,100),'polished_tuff':(117,126,111)}
NAMES=list(WOODS)+list(MASONRY)+list(POLISHED)
V23_EXCLUDED=set('stone_bricks smooth_stone polished_andesite polished_diorite quartz_block_bottom quartz_block_side quartz_block_top quartz_pillar_side quartz_pillar_top sandstone sandstone_top sandstone_bottom cut_sandstone dark_oak_planks white_concrete polished_blackstone grass_block_top gray_stained_glass terracotta green_terracotta light_gray_terracotta brown_terracotta cyan_terracotta red_terracotta yellow_terracotta blue_terracotta orange_terracotta'.split())
assert len(V23_EXCLUDED)==27 and not set(NAMES)&V23_EXCLUDED
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def col(rgb,delta=0):return tuple(max(0,min(255,round(x+delta))) for x in rgb)+(255,)
# All cross-tile marks are drawn in a toroidal coordinate system rather than clipped.
def wrap_poly(im,pts,fill):
 d=ImageDraw.Draw(im)
 for dx in (-64,0,64):
  for dy in (-64,0,64):d.polygon([(round(x+dx),round(y+dy)) for x,y in pts],fill=fill)
def wrap_line(im,pts,fill,w=1):
 d=ImageDraw.Draw(im)
 for dx in (-64,0,64):
  for dy in (-64,0,64):d.line([(round(x+dx),round(y+dy)) for x,y in pts],fill=fill,width=w,joint='curve')
def wood(name,rgb):
 # Four boards per tile; joints alternate offset and wrap; broad anime grain accents.
 im=Image.new('RGBA',(64,64),col(rgb));d=ImageDraw.Draw(im)
 rng=random.Random(960+list(WOODS).index(name))
 if name=='bamboo_mosaic':
  # Four parquet squares, each six slats; alternating orientation and border joints.
  for row in range(2):
   for j in range(2):
    x,y=j*32,row*32;v=col(rgb,rng.choice((-6,0,6)));d.rectangle((x,y,x+31,y+31),fill=col(rgb,-27))
    for k in range(5):
     st=1+k*6;shade=rng.randrange(-6,7)
     if (row+j)%2==0:
      d.rectangle((x+1,y+st,x+30,y+st+4),fill=col(rgb,shade))
      d.line((x+2,y+st,x+29,y+st),fill=col(rgb,shade+12))
      d.line((x+9,y+st+2,x+19,y+st+2),fill=col(rgb,shade-8))
     else:
      d.rectangle((x+st,y+1,x+st+4,y+30),fill=col(rgb,shade))
      d.line((x+st,y+2,x+st,y+29),fill=col(rgb,shade+12))
      d.line((x+st+2,y+9,x+st+2,y+19),fill=col(rgb,shade-8))
  return im
 for row in range(4):
  y=row*16;shade=[2,-5,6,-2][row]+rng.randrange(-3,4);base=col(rgb,shade)
  d.rectangle((0,y,63,y+15),fill=base)
  # Long, tapered highlights that cross x=0 continuously if necessary.
  for k in range(2):
   x=rng.randrange(64);yy=y+4+k*5;length=rng.randrange(14,32)
   wrap_poly(im,[(x,yy+1),(x+length*.35,yy),(x+length*.80,yy),(x+length,yy+1),(x+length*.65,yy+2),(x+4,yy+2)],col(rgb,shade+(7 if k==0 else -7)))
  if name not in ('bamboo_planks','birch_planks','warped_planks'):
   x=(rng.randrange(64));yy=y+8
   wrap_poly(im,[(x-4,yy),(x,yy-2),(x+4,yy),(x,yy+2)],col(rgb,shade-12))
   wrap_line(im,[(x-3,yy+1),(x+1,yy+2),(x+5,yy+1)],col(rgb,shade+7))
  # Periodic modular seams: an intentional joint at every row boundary and staggered end.
  d.line((0,y,63,y),fill=col(rgb,-26));d.line((0,y+1,63,y+1),fill=col(rgb,shade+13))
  seam=(0,32,16,48)[row] if name!='bamboo_planks' else (0,32,0,32)[row]
  wrap_line(im,[(seam,y+1),(seam,y+15)],col(rgb,-25))
  wrap_line(im,[(seam+1,y+2),(seam+1,y+14)],col(rgb,shade+9))
 return im
def masonry(name,rgb,w,h,mortar,variation):
 im=Image.new('RGBA',(64,64),col(mortar));rng=random.Random(1250+list(MASONRY).index(name));rows=64//h;cols=64//w
 for row in range(rows):
  y=row*h;offset=w//2 if row%2 and name not in ('deepslate_tiles','prismarine_bricks') else 0
  for unit in range(cols):
   x=unit*w+offset;shade=rng.randint(-variation,variation);r=lambda d:col(rgb,shade+d)
   # Every brick uses periodic unit geometry, so split units across the tile edges remain intact.
   wrap_poly(im,[(x+1,y+1),(x+w-1,y+1),(x+w-1,y+h-1),(x+1,y+h-1)],r(0))
   wrap_poly(im,[(x+1,y+1),(x+w-1,y+1),(x+w-3,y+3),(x+3,y+3),(x+3,y+h-3),(x+1,y+h-1)],r(12))
   wrap_poly(im,[(x+w-1,y+1),(x+w-1,y+h-1),(x+1,y+h-1),(x+3,y+h-3),(x+w-3,y+h-3),(x+w-3,y+3)],r(-12))
   if name=='prismarine_bricks':
    wrap_poly(im,[(x+7,y+16),(x+16,y+7),(x+25,y+16),(x+16,y+25)],r(8))
    wrap_line(im,[(x+7,y+16),(x+16,y+7),(x+25,y+16)],r(17))
    wrap_line(im,[(x+7,y+16),(x+16,y+25),(x+25,y+16)],r(-9))
   elif name in ('bricks','mud_bricks','tuff_bricks','end_stone_bricks'):
    # One broad painted fleck per unit, no pixel noise.
    cx=x+rng.randrange(6,w-9);cy=y+rng.randrange(5,h-5)
    wrap_poly(im,[(cx-2,cy),(cx+4,cy-1),(cx+8,cy),(cx+5,cy+2),(cx,cy+2)],r(6))
   elif name=='deepslate_tiles':
    wrap_line(im,[(x+5,y+5),(x+w-6,y+5)],r(8))
 return im
def polished(name,rgb):
 # Stone planes run continuously across the edges; no perimeter bevel pretending to be grout.
 im=Image.new('RGBA',(64,64),col(rgb));rng=random.Random(1470+list(POLISHED).index(name))
 for k in range(12):
  x,y=rng.randrange(64),rng.randrange(64);w=rng.randrange(9,24);h=rng.randrange(4,11);delta=rng.choice((-8,-5,5,8))
  wrap_poly(im,[(x,y),(x+w*.48,y-2),(x+w,y+2),(x+w*.82,y+h),(x+w*.26,y+h-2),(x-2,y+4)],col(rgb,delta))
 for k in range(8):
  x,y=rng.randrange(64),rng.randrange(64);w=rng.randrange(3,8)
  wrap_line(im,[(x,y),(x+w,y-1)],col(rgb,(-9 if k%2 else 11)))
 return im
def art():
 return {**{k:wood(k,v) for k,v in WOODS.items()},**{k:masonry(k,*v) for k,v in MASONRY.items()},**{k:polished(k,v) for k,v in POLISHED.items()}}
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def inspect_models(src,nat,keys):
 # Resolve inherited texture variable maps and face element lists from effective block models.
 prefix='assets/minecraft/models/block/'
 names={n for n in nat.namelist()+src.namelist() if n.startswith(prefix) and n.endswith('.json')};over=set(src.namelist())
 models={n[len(prefix):-5]:json.loads(src.read(n) if n in over else nat.read(n)) for n in names}
 cache={}
 def resolve(n,trail=()):
  if n in cache:return cache[n]
  if n in trail:return {},[]
  j=models.get(n,{})
  par=j.get('parent','');par=par.removeprefix('minecraft:').removeprefix('block/')
  t,e=resolve(par,trail+(n,)) if par in models else ({},[])
  t=t|j.get('textures',{});e=j.get('elements',e)
  cache[n]=(t,e);return t,e
 keyset=set(keys);count={k:0 for k in keys};tinted=[]
 def tex(v,t):
  seen=set()
  while isinstance(v,str) and v.startswith('#') and v not in seen:
   seen.add(v);v=t.get(v[1:],'')
  return v.removeprefix('minecraft:').removeprefix('block/') if isinstance(v,str) else ''
 for n in models:
  t,e=resolve(n)
  used={tex(v,t) for v in t.values()} & keyset
  for k in used:count[k]+=1
  for el in e:
   for f in el.get('faces',{}).values():
    k=tex(f.get('texture',''),t)
    if k in keyset and f.get('tintindex',-1)>=0:tinted.append((n,k))
 assert all(count.values()) and not tinted,(count,tinted)
 return count
def preview_art(images,path):
 cols=4;cw=300;ch=230;sheet=Image.new('RGB',(cols*cw,6*ch+42),'#25313d');d=ImageDraw.Draw(sheet)
 try:font=ImageFont.truetype('DejaVuSans.ttf',14);title=ImageFont.truetype('DejaVuSans.ttf',22)
 except OSError:font=ImageFont.load_default();title=font
 d.text((14,12),'NEKOMC / CEL ARCHITECTURE v28 - seamless 3x3 mosaics + zoom',font=title,fill='white')
 for i,(name,im) in enumerate(images.items()):
  x=(i%cols)*cw+7;y=(i//cols)*ch+42;d.rounded_rectangle((x,y,x+cw-12,y+ch-8),6,fill='#394654')
  tiled=Image.new('RGBA',(192,192))
  for yy in range(3):
   for xx in range(3):tiled.paste(im,(xx*64,yy*64))
  sheet.paste(tiled,(x+6,y+6));sheet.paste(im.resize((88,88),Image.Resampling.NEAREST),(x+201,y+6));sheet.paste(im.resize((32,32),Image.Resampling.NEAREST),(x+229,y+110));d.text((x+6,y+202),name.replace('_',' '),font=font,fill='white')
 sheet.save(path)
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha
 images=art();assert len(images)==24 and len({png(im) for im in images.values()})==24
 overlay={BLOCK+k+'.png':png(im) for k,im in images.items()};checks=[]
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as nat:
  names=set(src.namelist());nn=set(nat.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None
  counts=inspect_models(src,nat,images.keys())
  assert set('assets/minecraft/textures/block/'+k+'.png' for k in V23_EXCLUDED).isdisjoint(overlay)
  for k,im in images.items():
   p=BLOCK+k+'.png';assert p in names and p in nn and p+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(src.read(p))).convert('RGBA');orig=Image.open(io.BytesIO(nat.read(p))).convert('RGBA')
   assert old.size==(64,64) and orig.size==(16,16) and im.size==(64,64)
   assert old.getchannel('A').getextrema()==orig.getchannel('A').getextrema()==im.getchannel('A').getextrema()==(255,255)
   assert old.tobytes()!=im.tobytes() and overlay[p]!=nat.read(p)
   # Boundary differences compared against internal gradients: intended periodic joints can be darker.
   def dif(a,b):return max(abs(a[i]-b[i]) for i in range(3))
   px=im.load();xedge=max(dif(px[0,y],px[63,y]) for y in range(64));yedge=max(dif(px[x,0],px[x,63]) for x in range(64))
   xinside=max(dif(px[x,y],px[x-1,y]) for x in range(1,64) for y in range(64));yinside=max(dif(px[x,y],px[x,y-1]) for x in range(64) for y in range(1,64))
   assert xedge<=xinside+3 and yedge<=yinside+3,(k,xedge,yedge,xinside,yinside)
   checks.append({'name':p,'native_model_references':counts[k],'size':[64,64],'opaque_alpha_exact':True,'animated':False,'target_faces_tinted':False,'boundary_max_delta':[xedge,yedge],'internal_max_delta':[xinside,yinside],'sha256':hashlib.sha256(overlay[p]).hexdigest()})
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL ARCHITECTURE v28 | 24 original urban surfaces and cumulative CEL MINERAL';repl=overlay|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in src.infolist():z.writestr(copy.copy(info),repl.get(info.filename) if info.filename in repl else src.read(info.filename))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names
   assert {n for n in names if z.read(n)!=src.read(n)}==set(repl)
   assert all(z.read(n)==v for n,v in repl.items())
 if preview:preview_art(images,preview)
 return {'status':'PASS_OFFLINE','version':28,'architecture_textures':24,'wood_surfaces':11,'masonry_surfaces':11,'polished_surfaces':2,'v23_targets_preserved':27,'total_entries':len(names),'changed_entries':25,'other_entries_unchanged':len(names)-25,'native_models_changed':0,'blockstates_changed':0,'atlas_changed':0,'alpha_preserved':24,'tinted_faces_found':0,'animated_textures':0,'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}))
