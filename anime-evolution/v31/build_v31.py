"""CEL STADIUM v31: cumulative original sport furniture, modular rows and ball, plus particle repair.
Build works from a previously verified v30 pack and a locally installed official client. No world I/O.
"""
from pathlib import Path
import copy, hashlib, io, json, tempfile, zipfile
from PIL import Image
import build_v31_particle as particle
ROOT=Path(__file__).resolve().parent
OVERLAY=ROOT/'CEL-STADIUM-v31-OriginalAssets.zip'
OVERLAY_SHA='a319c2eb370af68adf9b7704125b00074376adffe12b294581026d5b9c32227b'
def digest(path,alg='sha256'):
 h=hashlib.new(alg)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def apply(source,native,out,expected_sha=None):
 source,native,out=map(Path,(source,native,out));need(not out.exists() and out.resolve()!=source.resolve(),'Output exists or overwrites source');need(digest(OVERLAY)==OVERLAY_SHA,'Overlay SHA mismatch')
 with tempfile.TemporaryDirectory(prefix='nekomc-v31-',dir=out.parent) as tmp:
  patched=Path(tmp)/'particle.zip';qp=particle.apply(source,native,patched,expected_sha=expected_sha)
  with zipfile.ZipFile(patched) as base, zipfile.ZipFile(OVERLAY) as overlay, zipfile.ZipFile(native) as game:
   names=set(base.namelist());add=set(overlay.namelist());need(len(names)==len(base.namelist())==12492,'Unexpected cumulative base');need(len(add)==len(overlay.namelist())==82 and not names&add and all(n.startswith('assets/nekomc/') for n in add),'Non-original or duplicate additions');need(overlay.testzip() is None,'Corrupt overlay')
   allnames=names|add|set(game.namelist());block=json.loads(game.read('assets/minecraft/atlases/blocks.json'));item=json.loads(game.read('assets/minecraft/atlases/items.json'));need(any(s.get('source')=='block' and s.get('prefix')=='block/' for s in block['sources']) and any(s.get('source')=='item' and s.get('prefix')=='item/' for s in item['sources']),'Unexpected official atlas layout')
   def tex_path(value):
    ns,path=value.split(':',1) if ':' in value else ('minecraft',value)
    need(path.startswith(('block/','item/')),'Texture outside supported atlas: '+value);q=f'assets/{ns}/textures/{path}.png';need(q in allnames,'Missing texture: '+q);return q
   def alias(t,ref):
    seen=set()
    while ref.startswith('#'):
     k=ref[1:];need(k in t and k not in seen,'Bad texture alias');seen.add(k);ref=t[k]
    return tex_path(ref)
   pngs=0;face_count=0;model_count=0;item_count=0;refs=set()
   for n in sorted(add):
    if n.endswith('.png'):
     with Image.open(io.BytesIO(overlay.read(n))) as im:im.verify()
     pngs+=1
    elif n.endswith('.json'):
     x=json.loads(overlay.read(n))
     if '/models/' in n:
      model_count+=1;t=x.get('textures',{});need('particle' in t,'Missing particle in new model');refs.add(alias(t,'#particle'))
      for ref in t.values():refs.add(alias(t,ref))
      for e in x.get('elements',[]):
       for f in e.get('faces',{}).values():refs.add(alias(t,f['texture']));face_count+=1
     elif '/items/' in n:
      item_count+=1;m=x['model']['model'];ns,path=m.split(':',1);need(f'assets/{ns}/models/{path}.json' in allnames,'Missing model: '+m)
   need(item_count==24 and model_count==24 and pngs==34,'Unexpected stadium inventory')
   ball=json.loads(overlay.read('assets/nekomc/models/item/stadium_ball.json'))
   for ref in ball['textures'].values():need(ref.startswith('nekomc:block/stadium/ball_'),'Ball model still outside atlas')
   for col in ('panel','seam','shade'):
    a=f'assets/nekomc/textures/stadium/ball_{col}.png';b=f'assets/nekomc/textures/block/stadium/ball_{col}.png';need(overlay.read(a)==overlay.read(b),'Compatibility alias differs')
   with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as result:
    for i in base.infolist():result.writestr(copy.copy(i),base.read(i.filename))
    for i in overlay.infolist():result.writestr(copy.copy(i),overlay.read(i.filename))
   with zipfile.ZipFile(out) as result:
    need(result.testzip() is None and len(result.namelist())==12574 and set(result.namelist())==names|add,'Cumulative integrity');need(all(result.read(n)==base.read(n) for n in names) and all(result.read(n)==overlay.read(n) for n in add),'Decoded bytes differ')
 return {'status':'PASS_OFFLINE','version':31,'particle_changes':qp['changed_entries'],'particle_faces_resolved':qp['faces_resolved'],'stadium_additions':82,'stadium_item_definitions':item_count,'stadium_models':model_count,'original_png_entries_including_aliases':pngs,'faces_resolved':face_count,'distinct_atlas_textures':len(refs),'existing_v30_unmodified_except_particle':12466,'native_entries_changed':0,'world_changes':0,'total_entries':12574,'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'R03 corrected ball pending actual client; structural plugin tested separately'}
