"""Read-only converter: exact seat coordinates + explicit sector/gate assignment -> compact StadiumCore plan."""
import argparse,csv,io,pathlib,re,sys
CARRIERS={'minecraft:red_nether_brick_stairs','minecraft:prismarine_brick_stairs','minecraft:polished_blackstone_brick_stairs'}
DIR={'north','south','east','west'}
def slug(s):
 if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,40}',s):raise ValueError('invalid identifier')
 return s
def xyz(x,y,z):
 p=tuple(map(int,(x,y,z)))
 if abs(p[0])>29999984 or abs(p[2])>29999984 or not -64<=p[1]<=319:raise ValueError('position out of bounds')
 return p
def table(path):
 with path.open('rb') as f:raw=f.read(20_000_001)
 if len(raw)>20_000_000:raise ValueError('input cap')
 return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
def convert(world,seats,gates,mapping=None):
 if not re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',world):raise ValueError('invalid world')
 if not 1<=len(seats)<=120000 or not 1<=len(gates)<=512:raise ValueError('seat/gate count')
 rows={};seen=set();sectors=set()
 for a in seats:
  x,y,z=xyz(a['x'],a['y'],a['z']);f=a['facing'];state=a['blockdata']
  if f not in DIR:raise ValueError('facing')
  m=re.fullmatch(r'(minecraft:[a-z0-9_]+)\[([^]]+)\]',state)
  if not m or m[1] not in CARRIERS:raise ValueError('unexpected seat carrier')
  parts=[p.split('=',1) for p in m[2].split(',')]
  if len(parts)!=4 or dict(parts)!={'facing':f,'half':'bottom','shape':'straight','waterlogged':'false'}:raise ValueError('seat state is not exact straight bottom dry stair')
  sector=slug(a['sector'] if 'sector' in a and a['sector'] else mapping[(a['tier'],f)])
  if (x,y,z) in seen:raise ValueError('duplicate seat')
  seen.add((x,y,z));sectors.add(sector);by_x=f in ('north','south');key=(sector,y,f,m[1],by_x,z if by_x else x);rows.setdefault(key,[]).append(x if by_x else z)
 gate_rows=[];gate_pos=set();gate_ids=set();gate_sectors=set()
 for a in gates:
  sector,id=slug(a['sector']),slug(a['id']);p=xyz(a['x'],a['y'],a['z'])
  if p in seen or p in gate_pos or (sector,id) in gate_ids:raise ValueError('gate overlap/duplicate')
  gate_pos.add(p);gate_ids.add((sector,id));gate_sectors.add(sector);gate_rows.append(('G',sector,id,*p))
 if gate_sectors!=sectors:raise ValueError('every sector needs explicit gate; no unknown sectors')
 result=[('H',world)]
 for (sector,y,f,carrier,by_x,orth),indices in sorted(rows.items()):
  indices.sort();start=prev=indices[0]
  def append(last):
   x,z=(start,orth) if by_x else (orth,start);result.append(('R',sector,x,y,z,last-start+1,1 if by_x else 0,0 if by_x else 1,f,carrier))
  for n in indices[1:]:
   if n!=prev+1 or n-start>=256:append(prev);start=n
   prev=n
  append(prev)
 if len(result)-1>6000:raise ValueError('row cap')
 result.extend(sorted(gate_rows));return '\n'.join('\t'.join(map(str,r)) for r in result)+'\n'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--world',required=True);p.add_argument('--seats',type=pathlib.Path,required=True);p.add_argument('--gates',type=pathlib.Path,required=True);p.add_argument('--mapping',type=pathlib.Path,help='explicit tier/facing/sector map only if seats have no sector column');a=p.parse_args()
 try:
  mapping=None
  if a.mapping:
   mapping={}
   for r in table(a.mapping):
    k=(r['tier'],r['facing']);s=slug(r['sector'])
    if k in mapping:raise ValueError('duplicate mapping')
    mapping[k]=s
  print(convert(a.world,table(a.seats),table(a.gates),mapping),end='');return 0
 except (ValueError,TypeError,KeyError,OSError) as exc:print('REJECTED: '+str(exc),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
