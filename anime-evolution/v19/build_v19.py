"""CEL BREEZE v19: original windborne leaf and petal illustrations.
Native particle definitions are checked, never overridden. No native pixels used for art.
"""
from pathlib import Path
import argparse, sys, json, zipfile, copy, math
from PIL import Image, ImageDraw
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'v16'))
from build_v16 import Icon, encode, digest
PART='assets/minecraft/textures/particle/'
DEF='assets/minecraft/particles/'
FAMILIES={
 'tinted_leaves':[f'leaf_{j}' for j in range(12)],
 'cherry_leaves':[f'cherry_{j}' for j in range(12)],
 'pale_oak_leaves':[f'pale_oak_{j}' for j in range(12)],
 **{f'{color}_poplar_leaves':[f'{color}_poplar_{j}' for j in range(1,5)] for color in ('red','orange','yellow')}
}
def gray(v):return (v,v,v,255)
def pale(v):return (v,min(255,v+4),max(0,v-3),255)
def make_leaf(colors,variant,shape):
 ink,base,shade,light,vein=colors
 i=Icon()
 if shape=='round':
  i.path((5,34),[(8,17,26,3,44,5),(54,6,56,4,60,4),(60,14,60,33,49,46),(37,60,15,62,7,48),(4,43,3,38,5,34)],base,ink,2.1)
  i.path((8,44),[(17,53,35,48,47,37),(54,29,57,14,59,8),(60,25,55,43,43,51),(28,62,14,57,8,44)],shade)
  i.path((12,34),[(13,21,28,12,43,11),(36,17,26,19,18,31),(15,36,13,38,12,34)],light)
  i.line([(7,54),(23,37),(39,22),(55,9)],vein,1.7)
  i.line([(23,37),(18,24)],vein,1.1);i.line([(32,28),(45,32)],vein,1.1)
 elif shape=='oak':
  i.path((6,52),[(8,42),(4,34),(12,26),(8,19),(21,15),(24,7),(35,10),(47,5),(58,5),(55,18),(59,23),(51,31),(54,38),(43,42),(41,51),(26,54),(17,59),(6,52)],base,ink,2.1)
  i.path((9,49),[(23,46,36,37,44,26),(50,19,53,11,56,7),(55,18),(59,23),(51,31),(54,38),(43,42),(41,51),(26,54),(17,59),(9,49)],shade)
  i.path((11,33),[(16,23,27,17,42,12),(37,18,28,24,23,32),(17,38,14,38,11,33)],light)
  i.line([(8,56),(24,39),(39,24),(55,8)],vein,1.7)
  i.line([(24,39),(16,28)],vein,1.1);i.line([(35,28),(45,35)],vein,1.1)
 elif shape=='poplar':
  i.path((5,35),[(8,26),(12,20),(11,17),(19,14),(21,11),(31,12),(36,8),(43,11),(49,5),(59,5),(58,15),(55,20),(55,27),(50,31),(51,38),(44,40),(42,48),(32,49),(26,55),(18,58),(8,51),(5,35)],base,ink,2.0)
  i.path((8,45),[(27,49,40,35,49,19),(53,12,56,8,59,6),(58,15),(55,20),(55,27),(50,31),(51,38),(44,40),(42,48),(32,49),(26,55),(18,58),(8,51),(8,45)],shade)
  i.path((10,34),[(17,22,32,14,43,14),(35,22,23,28,18,36),(16,39,10,39,10,34)],light)
  i.line([(8,56),(23,40),(39,24),(56,7)],vein,1.9)
  i.line([(25,39),(20,28)],vein,1.15);i.line([(34,29),(43,32)],vein,1.2)
 else:
  raise ValueError(shape)
 result=i.final()
 # Four orientations: both faces/angles retain similar projected size; particles rotate at runtime.
 return result.transpose((Image.Transpose.ROTATE_90,Image.Transpose.ROTATE_180,Image.Transpose.ROTATE_270)[variant-1]) if variant else result

def make_petal(tier,variant):
 palettes=[
  ('#bf7b9d','#f6b9dc','#e696c1','#ffe4f2','#d994bb'),
  ('#b56590','#e99bc5','#d87fae','#ffd6e8','#ca81a9'),
  ('#a85685','#e380b6','#c9659b','#ffc0df','#bf6096')]
 ink,base,shade,light,vein=palettes[tier]
 i=Icon()
 if variant%2==0:
  # Sakura petal: shallow cleft, curved sides and folded lower rim.
  i.path((6,14),[(17,5,26,5,32,10),(38,5,51,6,58,14),(62,28,51,44,40,53),(36,57,32,59,28,55),(15,45,6,32,5,22),(4,18,5,15,6,14)],base,ink,1.8)
  i.path((57,16),[(61,30,48,46,38,54),(34,57,31,57,28,55),(21,50,15,44,13,36),(29,46,43,35,57,16)],shade)
  i.path((10,17),[(15,9,25,9,30,15),(24,17,17,25,16,30),(11,31,9,24,10,17)],light)
  i.line([(32,53),(30,40),(34,22)],vein,1.6)
 else:
  # Slightly folded petal with an off-axis tip.
  i.path((7,13),[(20,5,30,5,36,10),(41,4,52,7,57,17),(63,29,54,44,43,54),(39,58,35,58,32,55),(20,47,10,37,6,24),(4,19,5,15,7,13)],base,ink,1.8)
  i.path((54,14),[(64,29,53,45,43,54),(39,58,35,58,32,55),(22,49,12,40,10,32),(24,41,43,33,54,14)],shade)
  i.path((10,18),[(16,10,26,9,34,11),(29,15,21,22,19,29),(14,33,9,25,10,18)],light)
  i.line([(38,54),(33,38),(39,20)],vein,1.5)
 im=i.final()
 if variant:im=im.transpose((Image.Transpose.ROTATE_90,Image.Transpose.ROTATE_180,Image.Transpose.ROTATE_270)[variant-1])
 return im

def art():
 result={}
 for j in range(12):
  tier=j//4;variant=j%4
  b=[118,102,87][tier]
  for family,func,shape in [('leaf',gray,'round'),('pale_oak',pale,'oak')]:
   pal=tuple(func(x) for x in (b-38,b+9,b-21,b+35,b-15))
   result[f'{family}_{j}']=make_leaf(pal,variant,shape)
 for j in range(12):result[f'cherry_{j}']=make_petal(j%3,j//3)
 palettes={
  'red':('#733327','#c8503d','#973127','#f68b64','#8e392e'),
  'orange':('#8d401c','#dc7430','#b34c1e','#ffad54','#a45527'),
  'yellow':('#995a24','#efac37','#c57c24','#ffe07b','#b17c26')}
 for family,pal in palettes.items():
  for j in range(1,5):result[f'{family}_poplar_{j}']=make_leaf(pal,j-1,'poplar')
 # 30 is an integer multiple of original 3px and 5px sheets. No atlas, frame or model edits.
 final={}
 for k,i in result.items():
  a=np.array(i.resize((30,30),Image.Resampling.LANCZOS));a[a[:,:,3]<24]=0
  if k.startswith('leaf_'):
   # Multiplicative biome tint: enforce exact neutral channels after AA.
   assert np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,0],a[:,:,2])
  final[k]=Image.fromarray(a,'RGBA')
 return final

def validate_definitions(n):
 nv=set(n.namelist());refs={}
 for k,ids in FAMILIES.items():
  p=DEF+k+'.json'; assert p in nv
  expected=['minecraft:'+x for x in ids]
  actual=json.loads(n.read(p))['textures'];assert actual==expected,(k,actual)
  for t in actual:refs.setdefault(t,[]).append(k)
 targets={v for ids in FAMILIES.values() for v in ids}
 for path in nv:
  if path.startswith(DEF) and path.endswith('.json'):
   for tex in json.loads(n.read(path)).get('textures',[]):
    if tex.removeprefix('minecraft:') in targets:
     assert path==DEF+refs[tex][0]+'.json',(path,tex)
 assert len(refs)==48 and set(x.removeprefix('minecraft:') for x in refs)==targets
 return targets

def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source!=out
 if expected_sha:assert digest(source)==expected_sha
 artset=art();mods={};stats=[]
 assert len(artset)==48 and len({encode(i) for i in artset.values()})==48
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as n:
  names=set(src.namelist());nv=set(n.namelist());assert src.testzip() is None and len(names)==len(src.namelist())
  assert set(artset)==validate_definitions(n)
  for k,im in artset.items():
   p=PART+k+'.png';assert p in names and p in nv and p+'.mcmeta' not in names and p+'.mcmeta' not in nv,k
   import io
   ref=Image.open(io.BytesIO(n.read(p))).convert('RGBA')
   assert ref.size==((3,3) if k.startswith('cherry_') else (5,5)),(k,ref.size)
   assert im.size==(30,30) and 30%ref.width==0
   a=np.array(im);old=np.array(ref)
   mask=a[:,:,3]>127;native_mask=old[:,:,3]>127
   coverage=float(mask.mean());native_cov=float(native_mask.mean())
   assert .39<=coverage<=.86 and abs(coverage-native_cov)<.28,(k,coverage,native_cov)
   bbox=im.getchannel('A').getbbox();assert bbox and (bbox[2]-bbox[0])>=24 and (bbox[3]-bbox[1])>=24,(k,bbox)
   y,x=np.where(mask);assert abs(x.mean()-14.5)<4 and abs(y.mean()-14.5)<4,(k,x.mean(),y.mean())
   small=im.resize(ref.size,Image.Resampling.LANCZOS);assert np.sum(np.array(small)[:,:,3]>127)>=4,k
   col=a[mask,:3].mean(axis=0);native_col=old[native_mask,:3].mean(axis=0)
   assert np.max(np.abs(col-native_col))<42,(k,col,native_col)
   if k.startswith('leaf_'):assert np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,0],a[:,:,2]),k
   mods[p]=encode(im);assert mods[p]!=src.read(p)
   stats.append({'id':k,'size':[30,30],'alpha_coverage':round(coverage,3),'native_alpha_coverage':round(native_cov,3),'mean_rgb':col.round(1).tolist(),'native_mean_rgb':native_col.round(1).tolist()})
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL BREEZE v19 | original ambient leaf and petal art';mods['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),mods.get(info.filename,src.read(info.filename)))
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names
   assert all(dst.read(k)==mods.get(k,src.read(k)) for k in names)
 if preview: make_preview(artset,preview)
 return {'status':'PASS','ambient_leaf_sprites':48,'particle_families':6,'original_art':True,'native_particles_unchanged':True,'biome_tint_neutral':True,'entries_changed':len(mods),'total_entries':len(names),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending client atlas and appearance','sprites':stats}

def make_preview(artset,path):
 canvas=Image.new('RGB',(1152,740),'#263b4a');d=ImageDraw.Draw(canvas)
 d.text((24,16),'NEKOMC CEL BREEZE v19 | 48 original ambient sprites',fill='#f7e6c6')
 for row,(family,ids) in enumerate(FAMILIES.items()):
  y=52+row*112;d.text((20,y+4),family,fill='#dce7f1')
  for j,k in enumerate(ids):
   im=artset[k]
   if family=='tinted_leaves':
    a=np.array(im);a[:,:,:3]=np.round(a[:,:,:3].astype(float)*np.array([.56,.86,.46])).astype('uint8');im=Image.fromarray(a,'RGBA')
   x=175+j*79
   big=im.resize((64,64),Image.Resampling.LANCZOS);canvas.paste(big,(x,y),big)
   small=im.resize((8,8),Image.Resampling.LANCZOS);canvas.paste(small,(x+29,y+74),small)
 canvas.save(path)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in q.items() if k!='sprites'}))

