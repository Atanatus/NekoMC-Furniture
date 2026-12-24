"""NekoMC CEL ARMORY v10. Original illustrated inventory armor and local UV-safe equipment finishing."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import argparse,io,zipfile,copy,json,hashlib
ROOT=Path(__file__).parent
ART=ROOT/'Armor-Master-v10.png'
BASE_SHA='5adfeeac7b2712c0f69c0b335c640d5cc8795f31c51983788136232991267960'
ART_SHA='64a41c4bea6fd3c38e2587395592118f5e40a12a98cff62dfc67122c1b3f87cc'
ITEM='assets/minecraft/textures/item/'
EQ='assets/minecraft/textures/entity/equipment/'
PARTS=('helmet','chestplate','leggings','boots')
PALETTES={
 'chainmail':[(26,38,53),(79,99,118),(151,175,190),(225,239,243)],
 'copper':[(77,37,43),(158,75,47),(231,139,83),(255,224,172)],
 'diamond':[(15,57,79),(37,136,157),(84,214,220),(222,255,248)],
 'golden':[(95,55,26),(184,116,29),(246,194,71),(255,249,194)],
 'iron':[(29,37,62),(89,104,144),(165,181,212),(250,250,243)],
 'netherite':[(32,25,45),(66,53,85),(118,103,145),(199,180,216)],
}
def sha(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def decode(raw):return Image.open(io.BytesIO(raw)).convert('RGBA')
def encode(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def rgbmap(a,material,lo=None,hi=None):
 a=np.asarray(a,dtype=np.float32);rgb=a[:,:,:3];alpha=a[:,:,3]
 l=rgb@np.array([.2126,.7152,.0722]);valid=l[alpha>32]
 if not len(valid):raise ValueError('empty alpha')
 if lo is None:lo=float(np.percentile(valid,3))
 if hi is None:hi=float(np.percentile(valid,97))
 v=np.clip((l-lo)/max(1.,hi-lo),0,1)
 # Four broad cel values with restrained transitions; darker ink remains readable at small scale.
 x=np.array([0,.27,.39,.61,.73,1]);y=np.array([0,1,1,2,2,3])
 t=np.interp(v,x,y);i=np.minimum(t.astype(int),2);f=t-i;pal=np.array(PALETTES[material],dtype=np.float32)
 out=pal[i]*(1-f[...,None])+pal[i+1]*f[...,None]
 out[alpha==0]=0
 return Image.fromarray(np.dstack((np.round(out).astype('uint8'),alpha.astype('uint8'))),'RGBA')
def masters():
 assert sha(ART)==ART_SHA
 im=Image.open(ART).convert('RGBA');w,h=im.size;assert w==h and w%2==0
 m={}
 for i,k in enumerate(PARTS):
  x=(i%2)*w//2;y=(i//2)*h//2;p=im.crop((x,y,x+w//2,y+h//2))
  alpha=p.getchannel('A'); bbox=alpha.point(lambda x:255 if x>22 else 0).getbbox()
  assert bbox and bbox[2]-bbox[0]>200 and bbox[3]-bbox[1]>200
  m[k]=p.crop(bbox)
 return m
def fit(master,old,mat):
 assert old.width==old.height and old.width<=64
 target=max(64,old.width)
 # Keep the exact existing logical alpha silhouette: trim overlays are not rescaled or repainted.
 mask=old.getchannel('A').resize((target,target),Image.Resampling.NEAREST);bbox=mask.getbbox();x0,y0,x1,y1=bbox
 base=rgbmap(old,mat).resize((target,target),Image.Resampling.NEAREST)
 if mat=='chainmail':
  # Original interlocking ring motif rather than the visually incorrect plate silhouette.
  dest=base.copy();d=ImageDraw.Draw(dest)
  for y in range(0,target,7):
   for x in range(-5+(y//7%2)*4,target,8):
    d.ellipse((x,y,x+7,y+6),outline='#31485e',width=2)
    d.arc((x,y,x+7,y+6),190,340,fill='#dceef2',width=1)
  dest.putalpha(mask);a=np.array(dest);a[a[:,:,3]==0,:3]=0
  return Image.fromarray(a,'RGBA')
 # Dark ink under uncovered portions of the original trim-compatible silhouette.
 base=Image.new('RGBA',(target,target),tuple(PALETTES[mat][0])+(255,))
 dest=base.copy()
 m=rgbmap(master,mat,lo=29,hi=239).resize((x1-x0,y1-y0),Image.Resampling.LANCZOS)
 dest.paste(m,(x0,y0),m.getchannel('A'))
 dest.putalpha(mask)
 a=np.array(dest);a[a[:,:,3]==0,:3]=0;dest=Image.fromarray(a,'RGBA')
 assert dest.getchannel('A').tobytes()==mask.tobytes()
 return dest
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out))
 assert source!=out and not out.exists()
 if expected_sha:assert sha(source)==expected_sha
 art=masters();mods={};items=[];equips=[]
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as vanilla:
  names=set(src.namelist());natives=set(vanilla.namelist())
  assert src.testzip() is None and len(names)==len(src.namelist())
  for mat in PALETTES:
   for part in PARTS:
    n=f'{ITEM}{mat}_{part}.png';assert n in names and n in natives and n+'.mcmeta' not in names
    old=decode(src.read(n));new=fit(art[part],old,mat);mods[n]=encode(new)
    assert len(np.unique(np.asarray(new)[:,:,0]))>(3 if mat=="chainmail" else 10)
    items.append((mat,part,old,new))
    definitions=json.loads(vanilla.read(f'assets/minecraft/items/{mat}_{part}.json'))
    assert definitions['model']['property']=='minecraft:trim_material'
    assert f'assets/minecraft/textures/trims/items/{part}_trim.png' in natives
  for mat in PALETTES:
   native_mat='gold' if mat=='golden' else mat
   for layer in ('humanoid','humanoid_baby','humanoid_leggings','horse_body','nautilus_body'):
    n=f'{EQ}{layer}/{native_mat}.png'
    if n not in natives:
     assert mat=='chainmail' and layer in ('horse_body','nautilus_body');continue
    assert n not in names and n+'.mcmeta' not in names and n+'.mcmeta' not in natives
    old=decode(vanilla.read(n));new=rgbmap(old,mat)
    assert new.size==old.size and new.getchannel('A').tobytes()==old.getchannel('A').tobytes()
    mods[n]=encode(new);assert mods[n]!=vanilla.read(n)
    equips.append((mat,layer,old,new))
  assert len(items)==24 and len(equips)==28
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL ARMORY v10 | illustrated armor and UV-safe cel layers';mods['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),mods.get(info.filename,src.read(info.filename)))
   for n in sorted(set(mods)-names):dst.writestr(n,mods[n])
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names|set(mods)
   assert all(dst.read(n)==mods.get(n,src.read(n)) for n in names)
   assert all(dst.read(n)==mods[n] for n in set(mods)-names)
   # Explicit guarantee that all models, trim assets, item definitions, metadata and shaders remain unchanged.
   assert all(dst.read(n)==src.read(n) for n in names if ('/models/' in n or '/items/' in n or '/trims/' in n or '/shaders/' in n or (n.endswith('.mcmeta') and n!='pack.mcmeta')))
  if preview:
   canvas=Image.new('RGB',(960,860),'#252c3b');draw=ImageDraw.Draw(canvas)
   for i,(mat,part,old,new) in enumerate(items):
    x=20+(i%4)*235;y=8+(i//4)*102
    draw.text((x,y),mat+' / '+part,fill='#dce6f8')
    o=old.resize((48,48),Image.Resampling.NEAREST);n=new.resize((76,76),Image.Resampling.NEAREST)
    canvas.paste(o,(x,y+22),o);canvas.paste(n,(x+65,y+16),n)
    sm=new.resize((16,16));canvas.paste(sm,(x+155,y+42),sm)
   for i,(mat,layer,old,new) in enumerate(equips):
    if layer!='humanoid':continue
    k=list(PALETTES).index(mat);x=18+k*155;y=630
    draw.text((x,y),mat+' UV',fill='#dce6f8')
    o=old.resize((128,64),Image.Resampling.NEAREST);n=new.resize((128,64),Image.Resampling.NEAREST)
    canvas.paste(o,(x,y+18),o);canvas.paste(n,(x,y+90),n)
   draw.text((20,820),'Old / new icons / 16px logical preview. UV before / after. Not a game screenshot.',fill='#dce6f8')
   canvas.save(preview)
 return {'status':'PASS','pack_sha1':sha(out,'sha1'),'pack_sha256':sha(out),'source_pack_sha256':sha(source),'armor_icons':len(items),'equipment_layers':len(equips),'changed_entries':len(mods),'total_entries':len(names|set(mods)),'trim_models_unchanged':True,'exact_equipment_alpha':True,'item_logical_alpha_unchanged':True,'native_model_changes':0,'native_blockstate_changes':0,'world_changes':0,'runtime_validation':'pending Minecraft; leather dyes, turtle and all trims unchanged'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha',default=BASE_SHA);a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))

