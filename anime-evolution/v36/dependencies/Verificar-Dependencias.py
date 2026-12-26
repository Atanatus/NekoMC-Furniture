"""Read-only dependency guard: native item or block texture overrides must not affect custom models."""
import argparse,importlib.util,json,sys,zipfile
from pathlib import Path
VERIFIER=Path(__file__).resolve().parents[2]/'v32'/'atlas'/'Verificar-Atlas.py'
if not VERIFIER.is_file():VERIFIER=Path(__file__).resolve().parents[1]/'atlas'/'Verificar-Atlas.py'
spec=importlib.util.spec_from_file_location('nekomc_atlas_v32',VERIFIER)
if spec is None or spec.loader is None:raise RuntimeError('Missing cumulative atlas verifier')
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
PREFIX='assets/minecraft/textures/'
KINDS=('item/','block/')

def target_ids(overlay,native_names):
 names=overlay.namelist()
 if not names or len(names)!=len(set(names)):raise ValueError('empty or duplicate target overlay')
 targets=set()
 for n in names:
  relative=n.removeprefix(PREFIX)
  if not n.startswith(PREFIX) or not relative.startswith(KINDS) or not n.endswith('.png') or n not in native_names:raise ValueError('target overlay must contain only exact native item/block PNG paths')
  targets.add(a.rid('minecraft:'+relative[:-4]))
 if len(targets)!=len(names):raise ValueError('duplicate logical target')
 return targets

class DependencyAudit(a.Audit):
 def __init__(self,resources,targets):
  super().__init__(resources);self.targets=set(targets);self.hits=set()
 def texture(self,model,value,tex,atlases,chain=()):
  # The inherited verifier recursively calls self.texture for aliases and
  # sprite objects. Observe the terminal resource ID in every effective binding.
  x=value.get('sprite') if isinstance(value,dict) else value
  if isinstance(x,str) and not x.startswith('#') and a.rid(x) in self.targets:self.hits.add((model,a.rid(x)))
  return super().texture(model,value,tex,atlases,chain)

def verify(pack,client,overlay):
 with zipfile.ZipFile(pack) as p,zipfile.ZipFile(client) as v,zipfile.ZipFile(overlay) as o:
  targets=target_ids(o,set(v.namelist()));audit=DependencyAudit(a.Resources(p,v),targets);q=audit.run()
  q.update(target_textures=len(targets),effective_custom_target_dependencies=len(audit.hits),target_dependencies=[{'model':m,'texture':t} for m,t in sorted(audit.hits)])
  return q

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('pack','client','overlay'):p.add_argument('--'+n,required=True,type=Path)
 x=p.parse_args()
 try:
  q=verify(x.pack,x.client,x.overlay);q.update(pack_sha256=a.sha(x.pack),client_sha256=a.sha(x.client),overlay_sha256=a.sha(x.overlay));q['status']='PASS' if not q['error_count'] and not q['effective_custom_target_dependencies'] else 'REVIEW_REQUIRED';print(json.dumps(q,indent=2));return 0 if q['status']=='PASS' else 1
 except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile) as e:print(json.dumps({'status':'REJECTED','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
