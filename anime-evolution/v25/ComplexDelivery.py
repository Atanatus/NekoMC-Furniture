"""NekoMC transactional complex release installer: server-only files, world never opened.
Operator must stop the server. Candidate paths confined to the bundle, and exact hashes pinned.
Retains old plugins, pack and configuration in a separate stage; refuses unknown state.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,tempfile,zipfile,sys
import PackDelivery as P
REL='pack/nekomc-clean.zip'
NAME=re.compile(r'NekoMC[A-Za-z0-9_-]+\.jar')
def need(ok,msg):
 if not ok:raise P.DeliveryError(msg)
def sha(x):return P.digest(x)
def same(path,expected):
 return path.is_file() and not path.is_symlink() and sha(path)==expected
def observed(p):
 need(not p.is_symlink(),'Symlink target refused')
 if not p.exists():return None
 need(p.is_file(),'Nonregular target');return sha(p)
def candidate(base,relative):
 need(type(relative) is str and relative and not Path(relative).is_absolute(),'Relative bundle candidate required')
 p=(base/relative).resolve(strict=True);need(p.is_relative_to(base),'Candidate escapes bundle')
 need(not (base/relative).is_symlink() and p.is_file(),'Unsafe candidate');return p
def valid_jar(p):
 need(p.stat().st_size<=32*1024*1024,'Plugin larger than limit')
 with zipfile.ZipFile(p) as z:
  names=z.namelist();need(len(names)==len(set(names)) and z.testzip() is None and 'plugin.yml' in names and any(n.endswith('.class') for n in names),'Invalid plugin jar')
def read_bundle(server,manifest):
 server=Path(server).resolve(strict=True);manifest=Path(manifest).resolve(strict=True)
 base=manifest.parent;need(not manifest.is_relative_to(server),'Bundle must live outside server')
 m=json.loads(manifest.read_text(encoding='utf-8'));need(m.get('schema')==1,'Manifest schema')
 folder=server/'plugins';need(folder.is_dir() and not folder.is_symlink() and folder.resolve().parent==server,'Unsafe plugin folder')
 installed=P.state_of(server,REL);need(installed['matches'] and installed['required'],'Current pack audit failed')
 oldpack=installed['info']['sha256'];pack=candidate(base,m['pack']['source']);pinfo=P.pack_qa(pack)
 need(pinfo['sha256']==m['pack']['sha256'],'Pack hash mismatch')
 need(oldpack in m['pack']['allowed_old']+[pinfo['sha256']],'Unexpected installed pack')
 entries=[];seen=set()
 for e in m['plugins']:
  name=e['target'];need(NAME.fullmatch(name) and name not in seen,'Bad plugin target');seen.add(name)
  p=candidate(base,e['source']);valid_jar(p);need(sha(p)==e['sha256'],'Plugin source hash mismatch '+name)
  dest=folder/name;current=observed(dest);need(current==e['sha256'] or current in e['allowed_old'],'Unexpected installed plugin '+name)
  entries.append({'target':name,'source':p,'new':e['sha256'],'old':current,'dest':dest})
 return server,manifest,installed,pack,pinfo,entries
def audit(server,manifest):
 s,_,old,pack,pinfo,entries=read_bundle(server,manifest)
 return {'status':'PASS','current_pack':old['info']['sha256'],'candidate_pack':pinfo['sha256'],'plugins':[{'target':e['target'],'current_sha256':e['old'],'candidate_sha256':e['new']} for e in entries],'world_changes':0}
def new_exclusive(src,dst,h):
 # Atomic creation without clobbering another actor: stage temp in destination folder, hard link is exclusive.
 fd,tmp=tempfile.mkstemp(prefix='.nekomc-complex-',dir=dst.parent);t=Path(tmp)
 try:
  with os.fdopen(fd,'wb') as out,src.open('rb') as f:shutil.copyfileobj(f,out);out.flush();os.fsync(out.fileno())
  need(sha(t)==h and observed(dst) is None,'New plugin target/source changed')
  os.link(t,dst);need(same(dst,h),'New plugin readback failed')
 finally:
  if t.exists():t.unlink()
def stage_bundle(server,manifest,stage):
 s,m,old,pack,pinfo,entries=read_bundle(server,manifest);stage=Path(stage).resolve()
 need(not stage.exists() and not stage.is_relative_to(s),'New stage outside server required')
 stage.mkdir(mode=0o700,parents=False,exist_ok=False);(stage/'plugins').mkdir()
 P.stage(s,REL,pack,stage/'pack-stage',pinfo['sha256'])
 plan={'schema':1,'server':str(s),'manifest_sha256':sha(m),'old_pack':old['info']['sha256'],'new_pack':pinfo['sha256'],'plugins':[]}
 for e in entries:
  name=e['target'];n=stage/'plugins'/('new-'+name);P.exclusive_copy(e['source'],n);need(same(n,e['new']),'Stage candidate readback')
  if e['old'] is not None:
   o=stage/'plugins'/('old-'+name);P.exclusive_copy(e['dest'],o);need(same(o,e['old']),'Stage backup readback')
  plan['plugins'].append({k:e[k] for k in ('target','old','new')})
 P.write_exclusive(stage/'complex-plan.json',json.dumps(plan,indent=2).encode())
 return plan
def stage_read(server,stage):
 s=Path(server).resolve(strict=True);stage=Path(stage).resolve(strict=True)
 need(not stage.is_relative_to(s),'Stage inside server');pf=stage/'complex-plan.json';need(pf.is_file() and not pf.is_symlink() and pf.stat().st_size<65536,'Unsafe complex plan')
 plan=json.loads(pf.read_text(encoding='utf8'));need(plan.get('schema')==1 and Path(plan['server']).resolve(strict=True)==s,'Wrong stage')
 folder=s/'plugins';need(folder.is_dir() and not folder.is_symlink() and not (stage/'plugins').is_symlink(),'Unsafe folder')
 seen=set()
 for e in plan['plugins']:
  n=e['target'];need(NAME.fullmatch(n) and n not in seen,'Invalid plan target');seen.add(n)
  need(same(stage/'plugins'/('new-'+n),e['new']),'Changed stage new '+n)
  if e['old'] is not None:need(same(stage/'plugins'/('old-'+n),e['old']),'Changed stage backup '+n)
 ps,pm,_,prop,pack=P.read_plan(stage/'pack-stage',s)
 need(pm['old_pack']==plan['old_pack'] and pm['new_pack']==plan['new_pack'],'Pack plan mismatch')
 return plan,s,stage,ps,pm,prop,pack
def revert_plugins(plan,s,stage):
 for e in reversed(plan['plugins']):
  n=e['target'];dst=s/'plugins'/n;cur=observed(dst)
  if cur==e['old']:continue
  need(cur==e['new'],'Plugin externally changed; refusing rollback '+n)
  if e['old'] is None:dst.unlink()
  else:P.atomic_copy(stage/'plugins'/('old-'+n),dst,e['old'],e['new'])
  need(observed(dst)==e['old'],'Plugin restore failed '+n)
def apply(server,stage,confirm=False):
 need(confirm,'Explicit --server-stopped required');plan,s,stage,ps,pm,prop,pack=stage_read(server,stage)
 with P.stopped_guard(s,(ps/'old.properties').read_bytes()):
  old=(pm['old_pack'],pm['old_properties']);new=(pm['new_pack'],pm['new_properties']);cur=P.hashes(prop,pack)
  if cur==new and all(observed(s/'plugins'/e['target'])==e['new'] for e in plan['plugins']):return {'status':'ALREADY_APPLIED','world_changes':0}
  need(cur==old and all(observed(s/'plugins'/e['target'])==e['old'] for e in plan['plugins']),'Partial or externally changed; use recovery, not overwrite')
  try:
   for e in plan['plugins']:
    n=e['target'];dst=s/'plugins'/n;src=stage/'plugins'/('new-'+n)
    if e['old']==e['new']:continue
    if e['old'] is None:new_exclusive(src,dst,e['new'])
    else:P.atomic_copy(src,dst,e['new'],e['old'])
   if old[0]!=new[0]:P.atomic_copy(ps/'new.pack.zip',pack,pm['new_pack'],pm['old_pack'])
   if old[1]!=new[1]:P.atomic_copy(ps/'new.properties',prop,pm['new_properties'],pm['old_properties'])
   need(P.hashes(prop,pack)==new and all(observed(s/'plugins'/e['target'])==e['new'] for e in plan['plugins']),'Postinstall hash mismatch')
  except BaseException:
   # Roll back only known states; no unknown external file is overwritten.
   P.restore(ps,pm,prop,pack);revert_plugins(plan,s,stage);raise
 return {'status':'INSTALLED','world_changes':0,'pack_sha1':P.pack_qa(pack)['sha1']}
def rollback(server,stage,confirm=False):
 need(confirm,'Explicit --server-stopped required');plan,s,stage,ps,pm,prop,pack=stage_read(server,stage)
 with P.stopped_guard(s,(ps/'old.properties').read_bytes()):
  need(P.known_pair(pm,P.hashes(prop,pack)) and all(observed(s/'plugins'/e['target']) in (e['old'],e['new']) for e in plan['plugins']),'External change: refusing rollback')
  P.restore(ps,pm,prop,pack);revert_plugins(plan,s,stage)
 return {'status':'RESTORED','world_changes':0}
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('action',choices=['audit','stage','apply','rollback']);a.add_argument('--server',type=Path,required=True);a.add_argument('--manifest',type=Path);a.add_argument('--stage',type=Path);a.add_argument('--server-stopped',action='store_true');x=a.parse_args()
 try:
  if x.action=='audit':q=audit(x.server,x.manifest)
  elif x.action=='stage':stage_bundle(x.server,x.manifest,x.stage);q={'status':'READY','world_changes':0}
  elif x.action=='apply':q=apply(x.server,x.stage,x.server_stopped)
  else:q=rollback(x.server,x.stage,x.server_stopped)
  print(json.dumps(q));return 0
 except Exception as e:print(json.dumps({'status':'FAIL','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())

