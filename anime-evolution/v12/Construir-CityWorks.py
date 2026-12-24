"""Build the NekoMC CityWorks extension against an authorized local Paper 26.4 install.
Never starts Paper or edits a world. Optional --plans validates a private local plan folder."""
from pathlib import Path
import argparse,subprocess,os,zipfile,hashlib,json,re,tempfile
R=Path(__file__).parent
BASE_SHA='fca4b8a0322e9b2ccf16f5478b888a01ada872ac1f12ea89ae36d16e119610d4'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(base,paper,jdk,out,qa,plans=None):
 base,paper,jdk,out,qa=map(Path,(base,paper,jdk,out,qa))
 assert sha(base)==BASE_SHA and not out.exists() and not qa.exists()
 ext='.exe' if os.name=='nt' else ''
 server=paper/'versions/26.4/paper-26.4.jar';java=jdk/'bin'/('java'+ext);javac=jdk/'bin'/('javac'+ext)
 libs=sorted((paper/'libraries').rglob('*.jar'))
 assert server.is_file() and java.is_file() and javac.is_file() and any('paper-api-26.4' in p.name for p in libs)
 cp=os.pathsep.join(map(str,[base,server,*libs]))
 def quote(s):return '"'+str(s).replace('\\','/')+'"'
 with tempfile.TemporaryDirectory(prefix='nekomc-city-',dir=out.parent) as tmp:
  tmp=Path(tmp);classes=tmp/'classes';classes.mkdir();args=tmp/'javac.args'
  args.write_text('-proc:none\n-encoding UTF-8\n--release 25\n-classpath '+quote(cp)+'\n-d '+quote(classes)+'\n'+'\n'.join(quote(R/n) for n in ('CityWorksPlan.java','CityWorks.java','ProbeCityWorks.java','ProbeNativeCity.java','Furniture.java')),encoding='utf-8')
  subprocess.run([str(javac),'@'+str(args)],check=True)
  run=subprocess.run([str(java),'-cp',str(classes),'nekomc.furniture.ProbeCityWorks'],check=True,capture_output=True,text=True)
  cmd=[str(java),'-Xmx1G','-cp',str(classes)+os.pathsep+cp,'nekomc.furniture.ProbeNativeCity']
  if plans:cmd.append(str(Path(plans).resolve()))
  native=subprocess.run(cmd,check=True,capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=tmp)
  print(run.stdout,native.stdout)
  def owned(n):return n.startswith('nekomc/furniture/') and n.endswith('.class') and n.split('/')[-1][:-6].split('$')[0] in {'Furniture','CityWorks','CityWorksPlan'}
  new={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class') if owned(p.relative_to(classes).as_posix())}
  assert all(f'nekomc/furniture/{n}.class' in new for n in ('Furniture','CityWorks','CityWorksPlan'))
  with zipfile.ZipFile(base) as z:old={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
  data={n:b for n,b in old.items() if not owned(n)};data.update(new)
  data['plugin.yml']=re.sub(rb'(?m)^version: .+$',b"version: '3.2-v12.0.2-cityworks-lab'",data['plugin.yml'])
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
   for name,b in sorted(data.items()):z.writestr(name,b)
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and all(z.read(n)==old[n] for n in old if not owned(n) and n!='plugin.yml')
  report={'status':'PASS','base_v11_1':BASE_SHA,'jar_sha256':sha(out),'catalog_unchanged':True,'unrelated_entries_unchanged':sum(not owned(n) and n!='plugin.yml' for n in old),'parser_probe':run.stdout.strip(),'native_registry_probe':native.stdout.strip(),'world_changes':0,'resource_pack_changes':0,'runtime_in_game':'pending'}
  qa.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for arg in ('base','paper','jdk','output','qa'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--plans',type=Path);a=p.parse_args()
 build(a.base,a.paper,a.jdk,a.output,a.qa,a.plans)
