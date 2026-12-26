"""Read-only CityWorks structural contract check. No Minecraft API, no world writes."""
from __future__ import annotations
import argparse, json, re, sys
from collections import Counter
from pathlib import Path
from dataclasses import dataclass

AIR={'minecraft:air','minecraft:cave_air','minecraft:void_air','minecraft:light'}
DIR={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}
OPPOSITE={'north':'south','south':'north','east':'west','west':'east'}
MAX_CELLS=2_000_000
STATE=re.compile(r'^[a-z0-9_.-]+:[a-z0-9_./-]+(?:\[[a-z0-9_]+=[a-z0-9_-]+(?:,[a-z0-9_]+=[a-z0-9_-]+)*\])?$')
def state(s):
    if not isinstance(s,str) or not STATE.fullmatch(s):raise ValueError('invalid block state')
    if '[' not in s:return s,{}
    n,p=s.split('[',1); kv=[tuple(x.split('=',1)) for x in p[:-1].split(',')]
    if len(dict(kv))!=len(kv):raise ValueError('duplicate block property')
    return n,dict(kv)
def canonical(s):
    n,p=state(s);return n+('['+','.join(f'{k}={v}' for k,v in sorted(p.items()))+']' if p else '')
def matches(expected,actual):
    n,p=state(expected);a,b=state(actual)
    return n==a and all(b.get(k)==v for k,v in p.items())
def pane(s):
    if s is None:return False
    n,_=state(s);return n.startswith('minecraft:') and (n.endswith('_glass_pane') or n=='minecraft:glass_pane')
def passable(s):return s is not None and state(s)[0] in AIR
def normalize_rect(r):
    if len(r)!=4 or any(type(v) is not int for v in r) or r[0]>r[2] or r[1]>r[3]:raise ValueError('invalid rectangle')
    return tuple(r)
def inside(r,x,z):return r[0]<=x<=r[2] and r[1]<=z<=r[3]
def area(r):return (r[2]-r[0]+1)*(r[3]-r[1]+1)
def cells(r):
    for z in range(r[1],r[3]+1):
        for x in range(r[0],r[2]+1):yield x,z
@dataclass
class Snapshot:
    world:str
    bounds:tuple
    palette:list
    data:list
    def __post_init__(self):
        if not isinstance(self.world,str) or not self.world:raise ValueError('missing world')
        if len(self.bounds)!=6 or any(type(v) is not int for v in self.bounds):raise ValueError('bounds')
        x,y,z,X,Y,Z=self.bounds;self.dx=X-x+1;self.dy=Y-y+1;self.dz=Z-z+1
        if min(self.dx,self.dy,self.dz)<1 or self.dx*self.dy*self.dz>MAX_CELLS:raise ValueError('invalid snapshot volume')
        if not self.palette or len(set(self.palette))!=len(self.palette):raise ValueError('palette must be unique')
        self.palette=[canonical(s) for s in self.palette]
        if len(set(self.palette))!=len(self.palette):raise ValueError('duplicate canonical palette')
        if len(self.data)!=self.dx*self.dy*self.dz or any(type(v)is not int or v<0 or v>=len(self.palette) for v in self.data):raise ValueError('snapshot not complete')
    @classmethod
    def load(cls,o):
        if not isinstance(o,dict) or o.get('schema')!=1:raise ValueError('unsupported snapshot schema')
        return cls(o['world'],tuple(o['bounds']),o['palette'],o['cells'])
    def get(self,c):
        x,y,z=c;X,Y,Z,xx,yy,zz=self.bounds
        if not(X<=x<=xx and Y<=y<=yy and Z<=z<=zz):return None
        return self.palette[self.data[((y-Y)*self.dz+(z-Z))*self.dx+(x-X)]]
def parse_plan(text,snap):
    header=None; edits={}; furniture=0
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith('#'):continue
        row=line.split('\t');tag=row[0]
        if tag=='H':
            if header or len(row)!=8:raise ValueError('invalid plan header')
            v=tuple(map(int,row[2:]));header=v
            if row[1]!=snap.world:raise ValueError('world mismatch')
            if any(v[k]>v[k+3] for k in range(3)):raise ValueError('inverted plan bounds')
            if snap.get(v[:3]) is None or snap.get(v[3:]) is None:raise ValueError('plan exceeds snapshot')
        elif tag=='B':
            if header is None or len(row)!=6:raise ValueError('invalid edit')
            c=tuple(map(int,row[1:4]))
            if not all(header[k]<=c[k]<=header[k+3] for k in range(3)) or c in edits:raise ValueError('duplicate or out-of-bounds edit')
            old,new=map(canonical,row[4:6]);edits[c]=(old,new)
        elif tag=='F':
            if header is None or len(row)!=6:raise ValueError('invalid F row')
            c=tuple(map(int,row[2:5]));rot=int(row[5])
            if not all(header[k]<=c[k]<=header[k+3] for k in range(3)) or rot not in range(4):raise ValueError('invalid furniture anchor')
            furniture+=1
        else:raise ValueError('unsupported plan row')
    if header is None:raise ValueError('missing plan header')
    return edits,furniture
def supports(s,full):
    if s is None:return False
    n,p=state(s)
    if n in full:return True
    # Deliberately only known top/double slabs. The bottom half and stairs require a separate profile/check.
    return n.startswith('minecraft:') and n.endswith('_slab') and p.get('type') in ('top','double') and p.get('waterlogged','false')=='false'
def audit(snapshot,contract,edits=None,furniture=0):
    edits=edits or {};errors=[];issues=[];stats=Counter()
    if not isinstance(contract,dict) or not (contract.get('floors') or any(pane(n) for o,n in edits.values())):raise ValueError('no audit targets')
    full=set(contract.get('full_cubes',[]))
    if not full or any(not STATE.fullmatch(s) or '[' in s or s in AIR or pane(s) for s in full):raise ValueError('explicit full cube allowlist required')
    for c,(old,new) in edits.items():
        actual=snapshot.get(c)
        if actual is None or not(matches(old,actual) or matches(new,actual)):errors.append(('expected_state_mismatch',c))
    if errors:return {'status':'FAIL','counts':dict(Counter(t for t,c in errors)),'issues':errors,'stats':{},'unvalidated_furniture':furniture}
    get=lambda c:edits[c][1] if c in edits else snapshot.get(c)
    covered=0
    for f in contract.get('floors',[]):
        y=f['y'];r=normalize_rect(f['rect'])
        if type(y)is not int or area(r)>MAX_CELLS:raise ValueError('floor contract')
        if snapshot.get((r[0],y,r[1])) is None or snapshot.get((r[2],y,r[3])) is None:raise ValueError('floor outside snapshot')
        voids=[]
        for v in f.get('voids',[]):
            vr=normalize_rect(v['rect'])
            if v.get('kind') not in ('atrium','lift','stair','service','other') or not inside(r,vr[0],vr[1]) or not inside(r,vr[2],vr[3]):raise ValueError('invalid declared void')
            voids.append(vr)
        for x,z in cells(r):
            if any(inside(v,x,z) for v in voids):stats['declared_void_cells']+=1;continue
            covered+=1
            if covered>MAX_CELLS:raise ValueError('contract exceeds cell limit')
            c=(x,y,z);s=get(c)
            if not supports(s,full):errors.append(('missing_floor_support',c));continue
            stats['supported_floor_cells']+=1
            if not(passable(get((x,y+1,z))) and passable(get((x,y+2,z)))):continue
            stats['clear_full_height_floor_cells']+=1
            for dx,dz in DIR.values():
                nx,nz=x+dx,z+dz;q=(nx,y,nz)
                # Full blocks, wall/pane and other obstructed cells are not a straight walking edge.
                if supports(get(q),full):continue
                if get(q) is None or get((nx,y+1,nz)) is None or get((nx,y+2,nz)) is None:
                    issues.append(('unverified_edge_boundary',c));continue
                if not(passable(get(q)) and passable(get((nx,y+1,nz))) and passable(get((nx,y+2,nz)))):continue
                below=get((nx,y-1,nz))
                if below is None:issues.append(('unverified_drop_depth',c))
                elif passable(below):errors.append(('open_drop_edge',c))
        for w in f.get('walk_rects',[]):
            wr=normalize_rect(w)
            if not inside(r,wr[0],wr[1]) or not inside(r,wr[2],wr[3]):raise ValueError('walk rectangle outside floor')
            for x,z in cells(wr):
                if not supports(get((x,y,z)),full) or not passable(get((x,y+1,z))) or not passable(get((x,y+2,z))):errors.append(('blocked_designated_walkway',(x,y,z)))
                else:stats['designated_walkway_cells']+=1
    # Changed panes cannot rely on physics: setBlockData(newData,false) leaves omitted directional properties at defaults.
    changed_panes={c for c,(o,n) in edits.items() if pane(n)}
    for c in sorted(changed_panes):
        n,p=state(get(c));stats['planned_panes']+=1
        if set(p)!=set(DIR)|{'waterlogged'} or any(v not in ('true','false') for v in p.values()):
            errors.append(('pane_properties_not_explicit',c));continue
        x,y,z=c
        for direction,(dx,dz) in DIR.items():
            neighbor=(x+dx,y,z+dz);ns=get(neighbor)
            if ns is None:issues.append(('pane_neighbor_unknown',c));continue
            nn,np=state(ns)
            if pane(ns):
                if p[direction]!='true' or np.get(OPPOSITE[direction],'false')!='true':errors.append(('pane_connection_not_reciprocal',c))
            elif nn in full and p[direction]!='true':errors.append(('pane_missing_full_cube_connection',c))
            elif passable(ns) and p[direction]!='false':errors.append(('pane_connection_into_air',c))
            elif nn not in full and not passable(ns):issues.append(('unsupported_pane_neighbor',c))
    counts=Counter(t for t,c in errors);warn=Counter(t for t,c in issues)
    return {'status':'FAIL' if errors else 'REVIEW' if issues or furniture else 'PASS','counts':dict(counts),'warnings':dict(warn),'stats':dict(stats),'issues':errors+issues,'unvalidated_furniture':furniture}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',required=True,type=Path);p.add_argument('--contract',required=True,type=Path);p.add_argument('--plan',type=Path);p.add_argument('--local-details',action='store_true');a=p.parse_args()
    try:
        snap=Snapshot.load(json.loads(a.snapshot.read_text(encoding='utf-8-sig')));contract=json.loads(a.contract.read_text(encoding='utf-8-sig'))
        edits,f=parse_plan(a.plan.read_text(encoding='utf-8-sig'),snap) if a.plan else ({},0)
        q=audit(snap,contract,edits,f)
        if not a.local_details:q.pop('issues',None)
        print(json.dumps(q,ensure_ascii=False,indent=2));return 0 if q['status']=='PASS' else 1 if q['status']=='FAIL' else 2
    except (ValueError,TypeError,KeyError,IndexError,OSError) as exc:
        # Redacted by default: filesystem paths and exception coordinates are not published.
        print(json.dumps({'status':'INVALID','error_type':type(exc).__name__}));return 3
if __name__=='__main__':sys.exit(main())
