"""Read-only circulation QA for explicit, schematic floor grids (no Minecraft I/O)."""
from collections import defaultdict, deque
from pathlib import Path
import argparse, json, re, sys

LABEL=re.compile(r'[A-Za-z0-9_-]{1,48}')
MODES={'stairs','lift','escalator','ramp'}
MAX_BYTES=2_000_000
MAX_CELLS=100_000

def require(ok,message):
    if not ok: raise ValueError(message)
def exact(obj,keys):
    require(isinstance(obj,dict) and set(obj)==set(keys),'Unexpected or missing schema fields')
def label(s):
    require(isinstance(s,str) and LABEL.fullmatch(s),'Invalid label');return s

def parse(plan):
    exact(plan,('version','floors','links','routes'))
    require(type(plan['version']) is int and plan['version']==1,'Unsupported schema version')
    floors={}; sizes={}; total=0
    require(isinstance(plan['floors'],list) and 1<=len(plan['floors'])<=24,'Floor count')
    for f in plan['floors']:
        exact(f,('id','grid')); ident=label(f['id']);grid=f['grid']
        require(ident not in floors and isinstance(grid,list) and 1<=len(grid)<=512,'Floor/grid count')
        require(all(isinstance(row,str) for row in grid),'Grid rows must be strings')
        n=len(grid[0]);require(1<=n<=512 and all(len(row)==n and set(row)<=set('.#DO') for row in grid),'Non-rectangular grid or invalid symbol')
        total+=len(grid)*n;require(total<=MAX_CELLS,'Grid cell cap exceeded')
        floors[ident]=grid;sizes[ident]=(n,len(grid))
    def point(p):
        require(isinstance(p,list) and len(p)==3,'Invalid point')
        f,x,z=p;require(isinstance(f,str) and f in floors and type(x) is int and type(z) is int,'Invalid point fields')
        w,h=sizes[f];require(0<=x<w and 0<=z<h,'Point outside grid');return f,x,z
    links=[]; seen=set()
    require(isinstance(plan['links'],list) and len(plan['links'])<=256,'Link count')
    for l in plan['links']:
        exact(l,('from','to','mode','direction','width'));a,b=point(l['from']),point(l['to']);mode=l['mode'];direction=l['direction'];width=l['width']
        require(a[0]!=b[0] and isinstance(mode,str) and mode in MODES and direction in ('forward','both') and type(width) is int and width in (1,2),'Invalid cross-floor link')
        edges=[(a,b,mode)]+([(b,a,mode)] if direction=='both' else [])
        require(not any(e in seen for e in edges),'Duplicate directed link')
        seen.update(edges)
        for start,end,_ in edges:links.append((start,end,mode,width))
    routes=[];names=set()
    require(isinstance(plan['routes'],list) and 1<=len(plan['routes'])<=64,'Route count')
    for r in plan['routes']:
        exact(r,('id','from','to','width','allow','doors'));ident=label(r['id']);a,b=point(r['from']),point(r['to']);width=r['width'];allow=r['allow'];doors=r['doors']
        require(ident not in names and type(width) is int and width in (1,2) and isinstance(allow,list) and all(isinstance(m,str) and m in MODES for m in allow) and len(set(allow))==len(allow) and doors in ('open','closed'),'Invalid route options')
        names.add(ident);routes.append((ident,a,b,width,frozenset(allow),doors))
    return floors,sizes,links,routes

def audit(plan,redact=False):
    floors,sizes,links,routes=parse(plan)
    # Width means square clearance for every path position, not a local count of nearby cells.
    # Anchor is the NW tile of a 1x1 or 2x2 sliding footprint. Door O is locked/obstacle;
    # D is a conditional openable door. No diagonal jumps and no implicit vertical transitions.
    masks={}
    for width,doors in {(r[3],r[5]) for r in routes}|{(w,'open') for _,_,_,w in links}:
        mask=set()
        allowed='.'+('D' if doors=='open' else '')
        for f,grid in floors.items():
            nx,nz=sizes[f]
            for z in range(nz-width+1):
                for x in range(nx-width+1):
                    if all(grid[z+dz][x+dx] in allowed for dz in range(width) for dx in range(width)):
                        mask.add((f,x,z))
        masks[(width,doors)]=mask
    blocked_links=[]
    for i,(a,b,mode,w) in enumerate(links):
        if a not in masks[(w,'open')] or b not in masks[(w,'open')]:blocked_links.append(i)
    valid_links=defaultdict(list)
    for i,(a,b,mode,w) in enumerate(links):
        if i not in blocked_links:valid_links[a].append((b,mode,w))
    results=[]
    for ident,a,b,w,allow,doors in routes:
        mask=masks[(w,doors)];reason=None;steps=None;visited=0
        if a not in mask:reason='START_CLEARANCE'
        elif b not in mask:reason='END_CLEARANCE'
        else:
            q=deque([(a,0)]);seen={a}
            while q:
                current,n=q.popleft();visited+=1
                if current==b:steps=n;break
                f,x,z=current
                adjacent=[(f,x+dx,z+dz) for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))]
                adjacent.extend(dest for dest,mode,cap in valid_links[current] if mode in allow and w<=cap)
                for nxt in adjacent:
                    if nxt in mask and nxt not in seen:seen.add(nxt);q.append((nxt,n+1))
            if steps is None:reason='NO_ROUTE'
        row={'status':'FAIL' if reason else 'PASS','reason':reason,'steps':steps,'visited':visited}
        if not redact:row['id']=ident
        results.append(row)
    counts=defaultdict(int)
    for row in results:
        if row['reason']:counts[row['reason']]+=1
    result={'status':'PASS_SCHEMATIC_ONLY' if not blocked_links and not counts else 'FAIL_SCHEMATIC','floors':len(floors),'grid_cells':sum(w*h for w,h in sizes.values()),'directed_links':len(links),'blocked_links':len(blocked_links),'route_count':len(routes),'passed':sum(r['status']=='PASS' for r in results),'failed':sum(counts.values()),'reason_counts':dict(counts),'runtime_review_required':True}
    if not redact:result.update(routes=results,blocked_directed_link_indexes=blocked_links)
    return result

def no_duplicate_pairs(pairs):
    result={}
    for key,value in pairs:
        require(key not in result,'Duplicate JSON key');result[key]=value
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('plan',type=Path);parser.add_argument('--redacted',action='store_true');args=parser.parse_args()
    try:
        with args.plan.open('rb') as f:raw=f.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'Plan exceeds byte limit')
        plan=json.loads(raw.decode('utf-8'),object_pairs_hook=no_duplicate_pairs)
        result=audit(plan,args.redacted)
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','detail':'Invalid schematic input' if args.redacted else str(e)}),file=sys.stderr);return 2
    print(json.dumps(result,indent=2));return 0 if result['status']=='PASS_SCHEMATIC_ONLY' else 1
if __name__=='__main__':sys.exit(main())
