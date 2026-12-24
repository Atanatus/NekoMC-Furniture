"""Build the NekoMC v11 arcade turbo plugin against a locally installed Paper 26.4 server and the original NekoMC foundation. Does not launch server, read worlds, or install anything."""
from pathlib import Path
import argparse,hashlib,zipfile,subprocess,tempfile,os,json,re,copy
R=Path(__file__).parent
BASE_SHA='d88c2201fb7d68b43786b193dd110dadedfed67c239c82a6b4e82d2079f629b4'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def build(base,paper,jdk,out,qa):
 base,paper,jdk,out,qa=map(Path,(base,paper,jdk,out,qa))
 assert sha(base)==BASE_SHA and not out.exists() and not qa.exists()
 ext='.exe' if os.name=='nt' else ''
 java=jdk/'bin'/('java'+ext);javac=jdk/'bin'/('javac'+ext)
 server=paper/'versions/26.4/paper-26.4.jar'
 assert server.is_file() and java.is_file() and javac.is_file()
 libs=sorted((paper/'libraries').rglob('*.jar'))
 assert any('paper-api-26.4' in p.name for p in libs)
 cp=os.pathsep.join(map(str,[base,server,*libs]))
 with tempfile.TemporaryDirectory(prefix='nekomc-turbo-',dir=out.parent) as tmp:
  tmp=Path(tmp);classes=tmp/'classes';classes.mkdir();args=tmp/'javac.args'
  def quote(s):return '"'+str(s).replace('\\','/').replace('"','\\"')+'"'
  args.write_text('-proc:none\n-encoding UTF-8\n--release 25\n-classpath '+quote(cp)+'\n-d '+quote(classes)+'\n'+'\n'.join(quote(R/n) for n in ('CoupeEngine.java','CoupeDynamics.java','VehicleProfiles.java','TurboDrive.java','ProbeTransport.java','ProbeTurbo.java')),encoding='utf-8')
  # Windows accepts classpath separators in an argfile; forward slashes keep quoting reliable.
  subprocess.run([str(javac),'@'+str(args)],check=True)
  tests={}
  for n in ('ProbeTransport','ProbeTurbo'):
   run=subprocess.run([str(java),'-cp',str(classes),'nekomc.furniture.'+n],check=True,capture_output=True,text=True,encoding='utf-8',errors='replace')
   tests[n]=run.stdout.splitlines();print(run.stdout,flush=True)
  families={'CoupeEngine','VehicleProfiles','TurboDrive'}
  def owned(n):return n.startswith('nekomc/furniture/') and n.endswith('.class') and n.split('/')[-1][:-6].split('$')[0] in families
  new={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class') if owned(p.relative_to(classes).as_posix())}
  assert all(f'nekomc/furniture/{n}.class' in new for n in families)
  with zipfile.ZipFile(base) as z:
   assert z.testzip() is None;old={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
   data={n:b for n,b in old.items() if not owned(n)}
   data.update(new)
   plugin=data['plugin.yml'].decode('utf-8');version,count=re.subn(r"(?m)^version: .+$","version: '3.2-v11.1-ctrl-lab'",plugin)
   assert count==1;data['plugin.yml']=version.encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
   for n,b in sorted(data.items()):z.writestr(n,b)
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==set(data)
   assert all(z.read(n)==old[n] for n in old if not owned(n) and n!='plugin.yml')
   assert all(z.read(n)==b for n,b in new.items())
   assert not any('Probe' in n for n in z.namelist() if n not in old)
 report={'status':'PASS','foundation_sha256':BASE_SHA,'jar_sha256':sha(out),'classes_replaced_or_added':sorted(new),'base_entries_unchanged':sum(n not in new and n!='plugin.yml' for n in old),'catalog_unchanged':True,'world_changes':0,'resource_pack_changes':0,'tests':tests,'runtime_validation':'pending in Minecraft with actual mounted rider; tested pure dynamics and native sprint-input integration'}
 qa.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--paper',type=Path,required=True);p.add_argument('--jdk',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--qa',type=Path,required=True);a=p.parse_args()
 build(a.base,a.paper,a.jdk,a.output,a.qa)

