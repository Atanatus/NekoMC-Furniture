#!/usr/bin/env python3
"""Synthetic integration through the v31 converter and v34 executable CLI."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
import test_preflight as t

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--converter',required=True,type=Path);a=p.parse_args()
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp);s=d/'synthetic_seat.tsv';g=d/'synthetic_gates.tsv';plan=d/'synthetic_plan.tsv';sc=d/'synthetic_tile.schem'
  s.write_text('x\ty\tz\tfacing\ttier\tblockdata\tsector\n1\t4\t2\tnorth\t1\t'+t.STATE+'\ta\n2\t4\t2\tnorth\t1\t'+t.STATE+'\ta\n',encoding='utf8')
  g.write_text('sector\tid\tx\ty\tz\na\tg\t3\t4\t2\n',encoding='utf8')
  converted=subprocess.run([sys.executable,'-B',str(a.converter),'--world','synthetic','--seats',str(s),'--gates',str(g)],check=True,capture_output=True,timeout=10)
  plan.write_bytes(converted.stdout);sc.write_bytes(t.schem(6,5,4,{(1,1,2):t.STATE,(2,1,2):t.STATE,(3,0,2):t.STONE}))
  cmd=[sys.executable,'-B',str(t.SCRIPT),'--plan',str(plan),'--schematic',str(sc),'--origin','0','3','0','--check-seat-clearance','--check-gates']
  run=subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=10);r=json.loads(run.stdout)
  assert r['status']=='PASS_OFFLINE_EXACT_STATES' and r['seats']==2 and r['gates']==1
  print(json.dumps(r,indent=2));return 0
if __name__=='__main__':sys.exit(main())
