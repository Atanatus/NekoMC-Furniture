"""NekoMC CEL COMPLEX v25 original catalog/wardrobe overlay integration."""
from pathlib import Path
import argparse,copy,hashlib,json,zipfile,io
from PIL import Image
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def apply(source,mobiliario,vestuario,out,expected_sha=None):
 source,mobiliario,vestuario,out=map(Path,(source,mobiliario,vestuario,out));assert not out.exists() and source.resolve()!=out.resolve()
 if expected_sha:assert digest(source)==expected_sha
 overlays={}
 for label,overlay,count,expected in [('mobiliario',mobiliario,110,'f49353aae03925d26f986e37ac5548e37edb07e6ff102e7cf07549004dc656ce'),('vestuario',vestuario,90,'6819bf8d7c2b0fdd48b3fb942402ed91f7f5623113f4e40c98a29abfd7a8c9f6')]:
  assert digest(overlay)==expected
  with zipfile.ZipFile(overlay) as z:
   names=z.namelist();assert len(names)==count==len(set(names)) and z.testzip() is None
   for k in names:
    assert k.startswith('assets/nekomc/') and not k.endswith('/') and '\\' not in k and all(x not in ('','.','..') for x in k.split('/')) and k not in overlays
    data=z.read(k)
    if k.endswith('.png'):
     im=Image.open(io.BytesIO(data));im.verify();assert im.width>0 and im.height>0 and im.width<=256 and im.height<=256
    elif k.endswith('.json'):json.loads(data)
    else:raise AssertionError(k)
    overlays[k]=data
 with zipfile.ZipFile(source) as src:
  names=set(src.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None and not names&overlays.keys()
  combined=names|set(overlays)
  def get(k):return overlays[k] if k in overlays else src.read(k)
  def model(ref):
   ns,path=ref.split(':',1) if ':' in ref else ('minecraft',ref)
   return f'assets/{ns}/models/{path}.json'
  def tex(ref):
   ns,path=ref.split(':',1) if ':' in ref else ('minecraft',ref)
   return f'assets/{ns}/textures/{path}.png'
  for k,v in overlays.items():
   if k.startswith('assets/nekomc/items/') and k.endswith('.json'):
    j=json.loads(v);assert model(j['model']['model']) in combined,(k,j)
   if k.startswith('assets/nekomc/models/') and k.endswith('.json'):
    j=json.loads(v)
    for name,value in j.get('textures',{}).items():
     if not value.startswith('#'):assert tex(value) in combined,(k,value)
   if k.startswith('assets/nekomc/equipment/') and k.endswith('.json'):
    j=json.loads(v)
    for layer,ls in j.get('layers',{}).items():
     for entry in ls:
      t=entry['texture'];ns,path=t.split(':',1);p=f'assets/{ns}/textures/entity/equipment/{layer}/{path}.png'
      assert p in combined,(k,p)
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL COMPLEX v25 | original furnishings, wardrobe and all CEL ATMOS art';mb=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),mb if info.filename=='pack.mcmeta' else src.read(info.filename))
   for k in sorted(overlays):dst.writestr(k,overlays[k])
  with zipfile.ZipFile(out) as dst:
   assert set(dst.namelist())==combined and dst.testzip() is None
   assert all(dst.read(k)==src.read(k) for k in names if k!='pack.mcmeta')
   assert all(dst.read(k)==v for k,v in overlays.items())
   assert json.loads(dst.read('assets/minecraft/blockstates/petrified_oak_slab.json'))['variants']['type=double,waterlogged=false']['model']=='nekomc:block/asfalto_portuario'
 return {'status':'PASS','original_additions':len(overlays),'furniture_assets':110,'wardrobe_assets':90,'previous_entries':len(names),'total_entries':len(combined),'previous_entry_changes':1,'native_changes':0,'world_changes':0,'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending client'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('mobiliario',type=Path);p.add_argument('vestuario',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.mobiliario,a.vestuario,a.output,a.base_sha);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))

