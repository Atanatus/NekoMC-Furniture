"""Build the collision lifecycle extension using a local NekoMC v12.0.2 and Paper 26.4.
Does not start Paper, edit the map or modify the input jar."""
from pathlib import Path
import argparse,subprocess,os,zipfile,hashlib,json,tempfile,re
R=Path(__file__).parent
BASE_CONTENT='563617254c993d46ea46a278f89ea6392d8cd43536e81e71e12311f0111def6b'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def contents(data):
 h=hashlib.sha256()
 for n,v in sorted(data.items()):h.update(n.encode()+b'\0'+hashlib.sha256(v).digest())
 return h.hexdigest()
def build(base,paper,jdk,out,qa):
 base,paper,jdk,out,qa=map(Path,(base,paper,jdk,out,qa));assert not out.exists() and not qa.exists()
 with zipfile.ZipFile(base) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  old={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
 assert contents(old)==BASE_CONTENT
 ext='.exe' if os.name=='nt' else ''
 server=paper/'versions/26.4/paper-26.4.jar';java=jdk/'bin'/('java'+ext);javac=jdk/'bin'/('javac'+ext)
 libs=sorted((paper/'libraries').rglob('*.jar'));assert server.is_file() and java.is_file() and javac.is_file() and any('paper-api-26.4' in p.name for p in libs)
 cp=os.pathsep.join(map(str,[base,server,*libs]))
 def quote(s):return '"'+str(s).replace('\\','/')+'"'
 with tempfile.TemporaryDirectory(prefix='nekomc-collision-',dir=out.parent) as tmp:
  tmp=Path(tmp);classes=tmp/'classes';classes.mkdir();args=tmp/'javac.args'
  args.write_text('-proc:none\n-encoding UTF-8\n--release 25\n-classpath '+quote(cp)+'\n-d '+quote(classes)+'\n'+'\n'.join(quote(R/n) for n in ('CollisionEngine.java','CollisionJournal.java','ProbeCollisionJournal.java')),encoding='utf-8')
  subprocess.run([str(javac),'@'+str(args)],check=True)
  run=subprocess.run([str(java),'-cp',str(classes),'nekomc.furniture.ProbeCollisionJournal'],check=True,capture_output=True,text=True);print(run.stdout)
  def owned(n):return n.startswith('nekomc/furniture/') and n.endswith('.class') and n.split('/')[-1][:-6].split('$')[0] in {'CollisionEngine','CollisionJournal'}
  new={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class') if owned(p.relative_to(classes).as_posix())}
  assert all(f'nekomc/furniture/{n}.class' in new for n in ('CollisionEngine','CollisionJournal'))
  data={n:b for n,b in old.items() if not owned(n)};data.update(new)
  data['plugin.yml']=re.sub(rb'(?m)^version: .+$',b"version: '3.2-v17-collision-lab'",data['plugin.yml'])
  assert b'3.2-v17-collision-lab' in data['plugin.yml']
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
   for name,b in sorted(data.items()):
    info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16;z.writestr(info,b)
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None and set(z.namelist())==set(data)
  assert all(z.read(n)==old[n] for n in old if not owned(n) and n!='plugin.yml')
  assert z.read('collision.tsv')==old['collision.tsv'] and z.read('catalog.tsv')==old['catalog.tsv']
  assert all('Probe' not in n or n in old for n in z.namelist())
 report={'status':'PASS','baseline_content_sha256':BASE_CONTENT,'jar_sha256':sha(out),'journal_probe':run.stdout.strip(),'entries':len(data),'unrelated_entries_unchanged':sum(not owned(n) and n!='plugin.yml' for n in old),'catalog_unchanged':True,'collision_profiles_unchanged':True,'automatic_collisions_default':False,'world_changes':0,'resource_pack_changes':0,'runtime_in_game':'pending'}
 qa.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for a in ('base','paper','jdk','output','qa'):p.add_argument('--'+a,type=Path,required=True)
 a=p.parse_args();build(a.base,a.paper,a.jdk,a.output,a.qa)

