"""Compile with locally authorized Paper 26.4 library and JDK25, without starting Paper."""
from pathlib import Path
import argparse,subprocess,os,zipfile,hashlib,json,tempfile
R=Path(__file__).parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(paper,jdk,out,qa):
 paper,jdk,out,qa=map(Path,(paper,jdk,out,qa));assert not out.exists() and not qa.exists()
 ext='.exe' if os.name=='nt' else ''
 server=paper/'versions/26.4/paper-26.4.jar';java=jdk/'bin'/('java'+ext);javac=jdk/'bin'/('javac'+ext)
 libs=sorted((paper/'libraries').rglob('*.jar'))
 assert server.is_file() and java.is_file() and javac.is_file() and any('paper-api-26.4' in p.name for p in libs)
 cp=os.pathsep.join(map(str,[server,*libs]))
 def quote(s):return '"'+str(s).replace('\\','/')+'"'
 with tempfile.TemporaryDirectory(prefix='nekomc-wardrobe-',dir=out.parent) as tmp:
  tmp=Path(tmp);classes=tmp/'classes';classes.mkdir();args=tmp/'javac.args'
  args.write_text('-proc:none\n-encoding UTF-8\n--release 25\n-classpath '+quote(cp)+'\n-d '+quote(classes)+'\n'+'\n'.join(quote(R/n) for n in ('WardrobeRules.java','Wardrobe.java')),encoding='utf-8')
  subprocess.run([str(javac),'@'+str(args)],check=True)
  run=subprocess.run([str(java),'-cp',str(classes),'nekomc.vestuario.WardrobeRules'],check=True,capture_output=True,text=True);print(run.stdout)
  data={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
  data['plugin.yml']=(R/'plugin.yml').read_bytes()
  assert 'nekomc/vestuario/Wardrobe.class' in data
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in sorted(data.items()):i=zipfile.ZipInfo(k,date_time=(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==set(data)
  result={'status':'PASS','paper':'26.4 local API','release':25,'sha256':sha(out),'plugin_entries':len(data),'rules':run.stdout.strip(),'runtime_validation':'pending Minecraft; no Paper start','world_changes':0}
 qa.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--paper',required=True,type=Path);p.add_argument('--jdk',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--qa',required=True,type=Path);a=p.parse_args();build(a.paper,a.jdk,a.out,a.qa)
