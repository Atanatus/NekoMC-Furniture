"""NekoMC v25 block-atlas repair. Offline only; preserve all original art.
Native 26.4 blocks atlas admits directory block/, not custom complex/ directory.
"""
from pathlib import Path
import argparse,collections,copy,hashlib,json,re,zipfile
MODEL='assets/nekomc/models/block/complex/'
OLD='assets/nekomc/textures/complex/'
NEW='assets/nekomc/textures/block/complex/'
OLDREF='nekomc:complex/'
NEWREF='nekomc:block/complex/'
ATLAS='assets/minecraft/atlases/blocks.json'
def sha(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def audit(pack,native):
 pn,nn=set(pack.namelist()),set(native.namelist())
 atlas=json.loads(native.read(ATLAS))['sources']
 assert ATLAS not in pn,'unexpected pack-specific atlas: review effective merged atlas'
 assert any(s.get('type')=='minecraft:directory' and s.get('source')=='block' and s.get('prefix')=='block/' for s in atlas)
 def check(ref):
  ns,path=ref.split(':',1) if ':' in ref else ('minecraft',ref)
  f=f'assets/{ns}/textures/{path}.png'
  exists=f in pn or f in nn
  matches=any(
   (s.get('type')=='minecraft:directory' and path.startswith(s['prefix'])) or
   (s.get('type')=='minecraft:single' and ref==s.get('resource'))
   for s in atlas)
  return exists,matches
 count=collections.Counter();problems=[]
 for k in sorted(pn):
  if not(k.startswith('assets/nekomc/models/block/') and k.endswith('.json')):continue
  j=json.loads(pack.read(k))
  for v in j.get('textures',{}).values():
   if not isinstance(v,str) or v.startswith('#'):continue
   e,m=check(v);count[e,m]+=1
   if not(e and m):problems.append({'model':k,'reference':v,'png_exists':e,'admitted_by_blocks_atlas':m})
 return count,problems
def apply(base,native,out,patch=None):
 base,native,out=map(Path,(base,native,out))
 assert base.resolve()!=out.resolve() and not out.exists()
 with zipfile.ZipFile(base) as src,zipfile.ZipFile(native) as nat:
  names=set(src.namelist());assert src.testzip() is None and len(names)==len(src.namelist())
  pre,problems=audit(src,nat)
  assert len(problems)==143 and len({p['model'] for p in problems})==26
  assert all(p['model'].startswith(MODEL) and p['reference'].startswith(OLDREF) and p['png_exists'] and not p['admitted_by_blocks_atlas'] for p in problems),problems
  oldtex=sorted(k for k in names if k.startswith(OLD) and k.endswith('.png'));assert len(oldtex)==54
  models=sorted(k for k in names if k.startswith(MODEL) and k.endswith('.json'));assert len(models)==26
  additions={NEW+k[len(OLD):]:src.read(k) for k in oldtex};assert not (names&additions.keys())
  replacements={}
  for k in models:
   j=json.loads(src.read(k));before=dict(j['textures'])
   assert before and all(v.startswith(OLDREF) for v in before.values())
   j['textures']={t:NEWREF+v[len(OLDREF):] for t,v in before.items()}
   for v in j['textures'].values():assert 'assets/nekomc/textures/'+v.split(':',1)[1]+'.png' in additions,v
   # Compare structure after restoring texture paths: all geometry and display transforms remain exact.
   inv=copy.deepcopy(j);inv['textures']=before;assert inv==json.loads(src.read(k))
   for e in j['elements']:
    for f in e['faces'].values():assert f['texture'].lstrip('#') in j['textures']
   replacements[k]=(json.dumps(j,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  # No atlas override; canonicalize references to vanilla directory source. Original legacy files stay byte-identical.
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),replacements.get(info.filename) if info.filename in replacements else src.read(info.filename))
   for k,v in additions.items():
    i=zipfile.ZipInfo(k,(2026,12,25,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;dst.writestr(i,v)
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names|additions.keys()
   assert all(dst.read(k)==src.read(k) for k in names if k not in replacements)
   assert all(dst.read(k)==v for k,v in (additions|replacements).items())
   assert all(dst.read(NEW+k[len(OLD):])==src.read(k) for k in oldtex)
   post,p2=audit(dst,nat);assert not p2,p2
   assert sum(pre.values())==sum(post.values())==3614
   assert pre[(True,True)]==3471 and post[(True,True)]==3614
  if patch:
   with zipfile.ZipFile(patch,'x',zipfile.ZIP_DEFLATED) as z:
    for k,v in sorted((additions|replacements).items()):
     i=zipfile.ZipInfo(k,(2026,12,25,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
  return {'status':'PASS_OFFLINE','base_sha256':sha(base),'candidate_sha256':sha(out),'candidate_sha1':sha(out,'sha1'),'entries_before':len(names),'entries_after':len(names)+len(additions),'reference_audit_before':{'admitted_existing':pre[(True,True)],'present_not_atlased':pre[(True,False)]},'reference_audit_after':{'admitted_existing':post[(True,True)],'missing_or_outside_atlas':len(p2)},'affected_model_ids':[k[len(MODEL):-5] for k in models],'models_references_only_changed':26,'pngs_copied_unchanged':54,'pngs_repainted':0,'atlas_overrides':0,'catalog_changes':0,'world_changes':0,'old_pngs_preserved':True,'patch_sha256':sha(patch) if patch else None,'native_atlas_sha256':hashlib.sha256(nat.read(ATLAS)).hexdigest(),'runtime_confirmation_pending':True}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--patch',type=Path);a=p.parse_args()
 q=apply(a.base,a.native,a.out,a.patch);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))

