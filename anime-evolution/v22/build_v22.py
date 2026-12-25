"""Restore the original NekoMC port asphalt carrier for the dry double petrified oak slab.
This exact dry-state carrier is recognized by NekoMC road/carril logic. Single slabs are native.
No game, plugins, world files, or native texture content are changed or distributed.
"""
import argparse,copy,hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image
import numpy as np
STATE='assets/minecraft/blockstates/petrified_oak_slab.json'
MODEL='assets/nekomc/models/block/asfalto_portuario.json'
TEXTURE='assets/nekomc/textures/block/asfalto_portuario.png'
def digest(path,alg='sha256'):
 h=hashlib.new(alg)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def resolve(variants,typ,wet):
 props={'type':typ,'waterlogged':str(wet).lower()}
 m=[v for k,v in variants.items() if all(props[a]==b for a,b in (p.split('=') for p in k.split(',')))]
 assert len(m)==1,(typ,wet,m)
 return m[0]
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert source.resolve()!=out.resolve() and not out.exists()
 if expected_sha:assert digest(source)==expected_sha
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as nat:
  names=set(src.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None
  assert STATE not in names and STATE in nat.namelist()
  nv=json.loads(nat.read(STATE))['variants'];assert set(nv)=={'type=bottom','type=double','type=top'}
  assert nv['type=bottom']['model']=='minecraft:block/petrified_oak_slab'
  assert nv['type=top']['model']=='minecraft:block/petrified_oak_slab_top'
  assert nv['type=double']['model']=='minecraft:block/oak_planks'
  # Original asphalt model and texture already in cumulative pack; only restore the blockstate binding.
  assert json.loads(src.read(MODEL))=={'parent':'minecraft:block/cube_all','textures':{'all':'nekomc:block/asfalto_portuario'}}
  im=Image.open(io.BytesIO(src.read(TEXTURE))).convert('RGBA');a=np.asarray(im)
  assert im.size==(64,64) and np.all(a[:,:,3]==255) and 25<a[:,:,:3].mean()<120
  v={'type=bottom':{'model':'minecraft:block/petrified_oak_slab'},
     'type=top':{'model':'minecraft:block/petrified_oak_slab_top'},
     'type=double,waterlogged=false':{'model':'nekomc:block/asfalto_portuario'},
     'type=double,waterlogged=true':{'model':'minecraft:block/oak_planks'}}
  outcomes=[]
  for t in ('bottom','top','double'):
   for wet in (False,True):
    orig=resolve(nv,t,wet);new=resolve(v,t,wet);changed=orig!=new
    assert changed==(t=='double' and not wet)
    outcomes.append({'type':t,'waterlogged':wet,'model':new['model'],'changed':changed})
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL ROAD v22 | restored dry asphalt carrier';metadata=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  override=json.dumps({'variants':v},indent=2).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),metadata if info.filename=='pack.mcmeta' else src.read(info.filename))
   dst.writestr(STATE,override)
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names|{STATE}
   assert all(dst.read(k)==src.read(k) for k in names if k!='pack.mcmeta')
   assert dst.read(TEXTURE)==src.read(TEXTURE) and dst.read(MODEL)==src.read(MODEL)
 if preview:im.resize((384,384),Image.Resampling.NEAREST).save(preview)
 return {'status':'PASS','carrier':'minecraft:petrified_oak_slab[type=double,waterlogged=false]','native_slab_states_checked':6,'native_slab_states_preserved':5,'asphalt_model_preserved':True,'texture_alpha_opaque':True,'native_textures_changed':0,'native_models_changed':0,'native_blockstate_overrides_added':1,'entries_added':1,'entries_changed':1,'total_entries':len(names)+1,'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending client; no world migration needed','variants':outcomes}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))