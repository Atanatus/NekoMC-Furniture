"""CEL ATLAS v26 metadata and exact atlas repair; no server or game modifications."""
from pathlib import Path
import argparse,copy,hashlib,json,tempfile,zipfile
import fix_complex_atlas as F

def apply(base,native,out):
 base,native,out=map(Path,(base,native,out))
 assert not out.exists() and out.resolve()!=base.resolve()
 with tempfile.TemporaryDirectory(prefix='atlas-v26-',dir=out.parent) as temp:
  fixed=Path(temp)/'fixed.zip'
  q=F.apply(base,native,fixed)
  with zipfile.ZipFile(fixed) as src:
   meta=json.loads(src.read('pack.mcmeta'))
   meta['pack']['description']='NekoMC CEL ATLAS v26 | CEL COMPLEX furniture atlas repair and all prior art'
   data=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
   with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as dst:
    for info in src.infolist():dst.writestr(copy.copy(info),data if info.filename=='pack.mcmeta' else src.read(info.filename))
   with zipfile.ZipFile(out) as dst,zipfile.ZipFile(native) as nat:
    assert dst.testzip() is None and set(dst.namelist())==set(src.namelist())
    assert all(src.read(k)==dst.read(k) for k in src.namelist() if k!='pack.mcmeta')
    counts,problems=F.audit(dst,nat);assert not problems and counts[(True,True)]==3614
   q.update({'candidate_sha256':F.sha(out),'candidate_sha1':F.sha(out,'sha1'),'metadata_changed':1,'version':26,'intermediate_atlas_sha256':F.sha(fixed),'native_changes':0})
 return q

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);a=p.parse_args()
 q=apply(a.base,a.native,a.out);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))
