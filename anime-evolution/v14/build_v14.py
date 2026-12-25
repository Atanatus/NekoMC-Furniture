"""CEL GEAR v14: local, dye-neutral cel finishing; no native assets distributed."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import zipfile,io,json,hashlib,copy,argparse
ITEM='assets/minecraft/textures/item/'
EQ='assets/minecraft/textures/entity/equipment/'
PARTS=('helmet','chestplate','leggings','boots','horse_armor')
LAYERS=('humanoid','humanoid_baby','humanoid_leggings','horse_body')
PALETTE={
 'dye':[(75,75,75),(150,150,150),(213,213,213),(248,248,248)],
 'leather':[(49,30,31),(100,68,46),(170,119,70),(231,185,120)],
 'horse':[(33,38,53),(79,91,107),(155,173,184),(229,239,243)],
 'turtle':[(24,46,43),(48,104,75),(101,177,106),(210,242,160)],
 'wing':[(33,42,66),(74,91,128),(144,173,200),(221,241,247)],
}
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def decode(raw):return Image.open(io.BytesIO(raw)).convert('RGBA')
def encode(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def cel(src,mat,size=None,details=False):
 a=np.array(src);mask=a[:,:,3];visible=mask>0
 if not np.any(visible):return src.copy()
 lum=a[:,:,:3]@np.array([.2126,.7152,.0722]);vals=lum[visible]
 lo,hi=np.percentile(vals,[2,98]);v=np.clip((lum-lo)/max(1,hi-lo),0,1)
 if size:
  # Bilinear luminance but exact nearest UV alpha. Extend transparent RGB by nearest opaque texel first.
  yy,xx=np.indices(mask.shape);pts=np.argwhere(visible)
  for y,x in np.argwhere(~visible):
   j=int(np.argmin((pts[:,0]-y)**2+(pts[:,1]-x)**2));v[y,x]=v[tuple(pts[j])]
  v=np.asarray(Image.fromarray(np.uint8(v*255)).resize(size,Image.Resampling.BICUBIC),dtype=float)/255
  mask=np.array(src.getchannel('A').resize(size,Image.Resampling.NEAREST))
  if details:
   H,W=mask.shape; y,x=np.indices((H,W));u=x/max(1,W-1);t=y/max(1,H-1)
   # Broad original cel planes and a slim directional highlight separated by ink.
   v=np.clip(.84*v+.16*(1-.65*u-.35*t),0,1)
   if mat=='wing':v=np.clip(v+.14*((u*2+t*.9)% .34<.065)-.13*((u*2+t*.9)% .34>.29),0,1)
   elif mat=='turtle':v=np.clip(v+.13*((u+t*.5)% .27<.045)-.10*((t+u*.3)% .28>.24),0,1)
   elif mat=='dye':v=np.clip(v+.12*((u+.65*t)%.47<.045),0,1)
 pal=np.array(PALETTE[mat],dtype=float)
 levels=np.interp(v,[0,.22,.33,.57,.70,.9,1],[0,0,1,1,2,2,3])
 i=np.minimum(levels.astype(int),2);f=levels-i
 rgb=np.round(pal[i]*(1-f[...,None])+pal[i+1]*f[...,None]).astype('uint8');rgb[mask==0]=0
 out=Image.fromarray(np.dstack((rgb,mask)),'RGBA')
 assert np.array_equal(np.array(out)[:,:,3],mask)
 if mat=='dye':assert np.all(rgb[:,:,0]==rgb[:,:,1]) and np.all(rgb[:,:,1]==rgb[:,:,2])
 return out
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source!=out
 if expected_sha:assert digest(source)==expected_sha
 mods={};audit=[];icons=[];equips=[];empty=[]
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as n:
  names=set(src.namelist());nv=set(n.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None
  d=json.loads(n.read('assets/minecraft/equipment/leather.json'))['layers']
  for layer in LAYERS:
   assert d[layer][0]['texture']=='minecraft:leather' and 'dyeable' in d[layer][0]
   assert d[layer][1]['texture']=='minecraft:leather_overlay' and 'dyeable' not in d[layer][1]
  requests=[(ITEM+'leather_'+p+s+'.png',('horse' if p=='horse_armor' else 'leather') if s else 'dye',True) for p in PARTS for s in ('','_overlay')]
  requests += [(ITEM+x+'.png',m,True) for x,m in [('turtle_helmet','turtle'),('elytra','wing'),('elytra_broken','wing')]]
  requests += [(EQ+l+'/leather'+s+'.png',('horse' if l=='horse_body' else 'leather') if s else 'dye',False) for l in LAYERS for s in ('','_overlay')]
  requests += [(EQ+l+'/turtle_scute.png','turtle',False) for l in ('humanoid','humanoid_baby')]
  requests += [(EQ+'wings/elytra.png','wing',False)]
  for path,mat,is_item in requests:
   assert path in nv and path+'.mcmeta' not in nv and path+'.mcmeta' not in names
   official=decode(n.read(path));old=decode(src.read(path)) if path in names else official
   assert old.getchannel('A').tobytes()==official.getchannel('A').resize(old.size,Image.Resampling.NEAREST).tobytes()
   if not official.getchannel('A').getbbox():
    assert not old.getchannel('A').getbbox();empty.append(path);continue
   size=(64,64) if is_item else None
   new=cel(official,mat,size,is_item);assert new.getchannel('A').tobytes()==official.getchannel('A').resize(new.size,Image.Resampling.NEAREST).tobytes()
   assert (new.size==(64,64) if is_item else new.size==official.size)
   mods[path]=encode(new);assert mods[path]!=(src.read(path) if path in names else n.read(path))
   (icons if is_item else equips).append((path,mat,new))
   audit.append({'asset':path,'size':new.size,'dye_neutral':mat=='dye','mask_exact':True})
  assert len(icons)==12 and len(equips)==11 and len(empty)==1
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL GEAR v14 | dye-safe cel accessories';mods['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),mods.get(info.filename,src.read(info.filename)))
   for path in sorted(set(mods)-names):dst.writestr(path,mods[path])
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names|set(mods)
   assert all(dst.read(k)==mods.get(k,src.read(k)) for k in names)
   assert all(dst.read(k)==src.read(k) for k in names if ('/models/' in k or '/items/' in k or '/trims/' in k or '/shaders/' in k or '/blockstates/' in k))
   assert all(dst.read(k)==mods[k] for k in mods)
 if preview:
  canvas=Image.new('RGB',(960,640),'#222b3c');d=ImageDraw.Draw(canvas)
  d.text((24,12),'CEL GEAR v14 | dye-safe colour tests | schematic preview',fill='#e8f4ff')
  dyes=[(169,101,64),(226,55,72),(59,155,220),(90,175,88),(177,84,204),(235,235,235)]
  for i,p in enumerate(PARTS):
   px=24+(i%5)*186
   d.text((px,42),p,fill='#cddbf1')
   base=next(q[2] for q in icons if q[0]==ITEM+'leather_'+p+'.png')
   over=next((q[2] for q in icons if q[0]==ITEM+'leather_'+p+'_overlay.png'),None)
   for j,dy in enumerate(dyes):
    a=np.array(base);a[:,:,:3]=np.round(a[:,:,:3].astype(float)*np.array(dy)/255).astype('uint8');im=Image.fromarray(a,'RGBA')
    if over is not None:im.alpha_composite(over)
    loc=(px+(j%3)*55,64+(j//3)*64)
    im=im.resize((54,54),Image.Resampling.LANCZOS);canvas.paste(im,loc,im)
  for i,(name,mat,im) in enumerate(icons):
   if mat not in ('wing','turtle'):continue
   px=24+([a[0] for a in icons if a[1] in ('wing','turtle')].index(name))*290
   d.text((px,208),name.rsplit('/',1)[1],fill='#cddbf1')
   canvas.paste(im.resize((128,128)),(px,229),im.resize((128,128)))
  for i,(name,mat,im) in enumerate(equips):
   px=24+(i%6)*155;py=382+(i//6)*112
   d.text((px,py),name.split('/')[-2]+' '+name.split('/')[-1][:-4],fill='#cddbf1')
   k=im.resize((128,64),Image.Resampling.NEAREST);canvas.paste(k,(px,py+18),k)
  canvas.save(preview)
 return {'status':'PASS','pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'changed_entries':len(mods),'total_entries':len(names|set(mods)),'gear_icons':len(icons),'equipment_layers':len(equips),'transparent_native_overlay_preserved':empty,'masks_exact':True,'dye_neutral':True,'models_unchanged':True,'world_changes':0,'runtime_validation':'pending client','assets':audit}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))

