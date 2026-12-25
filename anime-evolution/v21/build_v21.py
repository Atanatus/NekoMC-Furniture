"""NekoMC CEL GRIP v21: restore the intended handedness of original tools.
No native art copied into output by this patch, no models, items or worlds modified.
"""
import argparse,copy,hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
TIERS=('wooden','stone','copper','iron','golden','diamond','netherite')
TYPES=('axe','hoe','pickaxe','shovel','sword')
IDS=tuple(t+'_'+k for t in TIERS for k in TYPES)+('shears',)
PREFIX='assets/minecraft/textures/item/'
def digest(path,alg='sha256'):
 h=hashlib.new(alg)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def decode(raw):return Image.open(io.BytesIO(raw)).convert('RGBA')
def encode(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def head_delta(im):
 alpha=im.getchannel('A'); box=alpha.getbbox();assert box
 a=np.asarray(alpha.crop(box).resize((64,64),Image.Resampling.NEAREST))>=128
 y,x=np.indices(a.shape);u=x-y;v=x+y-63
 grip=a&(u<=-10)&(u>=-50);assert grip.sum()>20
 fit=np.polyfit(u[grip],v[grip],1)
 head=a&(u>=15);assert head.sum()>20
 return float(np.mean(v[head]-np.polyval(fit,u[head])))
def clean(im,flip):
 box=im.getchannel('A').getbbox();assert box
 if flip:
  crop=im.crop(box).transpose(Image.Transpose.TRANSVERSE).resize((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS)
  dst=Image.new('RGBA',im.size);dst.paste(crop,box[:2]);im=dst
 a=np.array(im);mask=a[:,:,3]>=128
 a[:,:,3]=np.where(mask,255,0);a[~mask,:3]=0
 return Image.fromarray(a,'RGBA')
def preview(art,path):
 can=Image.new('RGB',(960,760),'#304152');d=ImageDraw.Draw(can)
 d.text((16,12),'NEKOMC CEL GRIP v21 | original tool art: before / corrected',fill='#f1e4c9')
 keys=['wooden_axe','stone_axe','copper_axe','iron_axe','golden_axe','diamond_axe','netherite_axe','wooden_hoe','stone_hoe','copper_hoe','iron_hoe','golden_hoe','diamond_hoe','netherite_hoe','wooden_pickaxe','wooden_shovel','wooden_sword','shears']
 for i,key in enumerate(keys):
  x=10+(i%6)*158;y=42+(i//6)*232;d.text((x+3,y),key,fill='white')
  for j,im in enumerate(art[key]):
   big=im.resize((96,96),Image.Resampling.NEAREST);can.paste(big,(x+27,y+17+j*103),big)
 can.save(path)
def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert source.resolve()!=out.resolve() and not out.exists()
 if expected_sha:assert digest(source)==expected_sha
 report=[];mods={};art={}
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as nat:
  names=set(src.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None
  for k in IDS:
   path=PREFIX+k+'.png';assert path in names and path in nat.namelist() and path+'.mcmeta' not in names
   before=decode(src.read(path));ref=decode(nat.read(path));assert before.size==(64,64) and ref.size==(16,16)
   flip=k.endswith(('_axe','_hoe'))
   after=clean(before,flip);a=np.asarray(before);b=np.asarray(after)
   assert set(np.unique(b[:,:,3]))=={0,255} and not np.any(b[b[:,:,3]==0,:3])
   coverage=(b[:,:,3]>0).sum()/max(1,(a[:,:,3]>=128).sum());assert .85<coverage<1.17,(k,coverage)
   assert after.getchannel('A').getbbox() and abs(b[:,:,3].sum()/255-(a[:,:,3]>=128).sum())<100
   old_delta=head_delta(before);new_delta=head_delta(after);ref_delta=head_delta(ref)
   if flip:assert old_delta>7 and new_delta<-7 and ref_delta<-4,(k,old_delta,new_delta,ref_delta)
   else:assert abs(new_delta-old_delta)<3,(k,old_delta,new_delta)
   mods[path]=encode(after);assert mods[path]!=src.read(path)
   art[k]=(before,after)
   model='assets/minecraft/models/item/'+k+'.json'
   item='assets/minecraft/items/'+k+'.json'
   assert model in nat.namelist() and item in nat.namelist()
   for refpath in (model,item):
    if refpath in names:assert src.read(refpath)==nat.read(refpath),(k,refpath,'unexpected override')
   report.append({'item':k,'reflected':flip,'before_head_offset':round(old_delta,2),'after_head_offset':round(new_delta,2),'native_head_offset':round(ref_delta,2),'partial_alpha_removed':int(np.count_nonzero((a[:,:,3]>0)&(a[:,:,3]<255)))})
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL GRIP v21 | corrected tools and clean held silhouettes';mods['pack.mcmeta']=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),mods.get(info.filename,src.read(info.filename)))
  with zipfile.ZipFile(out) as dst:
   assert set(dst.namelist())==names and dst.testzip() is None
   assert all(dst.read(k)==mods.get(k,src.read(k)) for k in names)
  # Other exposed tools/weapons retain every texture/model/item definition, including each draw state.
  refs=('bow','crossbow','trident','mace','fishing_rod','brush','flint_and_steel','shield','spyglass','carrot_on_a_stick','warped_fungus_on_a_stick')
  related=[n for n in names if n.startswith(('assets/minecraft/textures/item/','assets/minecraft/models/item/','assets/minecraft/items/')) and any(Path(n).stem.startswith(q) for q in refs)]
  assert not set(related)&set(mods)
 if preview_path:preview(art,preview_path)
 return {'status':'PASS','reviewed_tools':36,'corrected_axes':7,'corrected_hoes':7,'binary_alpha_tools':36,'native_model_changes':0,'native_item_definition_changes':0,'native_reference_orientation_verified':True,'other_weapon_state_assets_unchanged':len(related),'total_entries':len(names),'entries_changed':len(mods),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending in Minecraft first/third person and offhand','items':report}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in q.items() if k!='items'}))