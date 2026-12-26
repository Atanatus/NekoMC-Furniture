#!/usr/bin/env python3
"""Read-only exact StadiumCore seat-manifest checks against explicit Sponge v2 world tiles."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import argparse,json,re,sys,zlib
from sponge_v2 import load_schematic,read_bounded,MAX_COMPRESSED,AIR,SOLID,Schematic,check

MAX_PLAN=3_000_000
MAX_SEATS=120_000
MAX_ROWS=6_000
MAX_GATES=512
MAX_TILES=64
MAX_TOTAL_VOLUME=16_000_000
MAX_TOTAL_COMPRESSED=32_000_000
WORLD_LIMIT=29_999_984
CARRIERS={'minecraft:red_nether_brick_stairs','minecraft:prismarine_brick_stairs','minecraft:polished_blackstone_brick_stairs'}
DIRECTIONS={'north','south','east','west'}
PROPS={'facing','half','shape','waterlogged'}
WORLD_RE=re.compile(r'[A-Za-z0-9_.-]{1,100}',re.ASCII)
SLUG_RE=re.compile(r'[a-z0-9][a-z0-9_-]{0,40}',re.ASCII)
INT_RE=re.compile(r'[+-]?[0-9]{1,10}',re.ASCII)
STATE_RE=re.compile(r'([a-z0-9_.-]+:[a-z0-9_/.-]+)(?:\[([^\[\]]+)\])?',re.ASCII)
PROP_RE=re.compile(r'([a-z0-9_.-]+)=([a-z0-9_.-]+)',re.ASCII)
Pos=tuple[int,int,int]

@dataclass(frozen=True)
class Seat:
    sector:str
    pos:Pos
    facing:str
    carrier:str
    def expected(self):
        return {'facing':self.facing,'half':'bottom','shape':'straight','waterlogged':'false'}
    def state(self):
        return self.carrier+'['+','.join(f'{k}={v}' for k,v in self.expected().items())+']'

@dataclass(frozen=True)
class Gate:
    sector:str
    id:str
    pos:Pos

@dataclass
class Plan:
    world:str
    seats:dict[Pos,Seat]
    gates:list[Gate]
    rows:int

@dataclass
class Tile:
    origin:Pos
    schem:Schematic
    @property
    def end(self):
        return tuple(v+d-1 for v,d in zip(self.origin,(self.schem.width,self.schem.height,self.schem.length)))
    def contains(self,p):
        return all(a<=v<=b for a,v,b in zip(self.origin,p,self.end))
    def block(self,p):
        assert self.contains(p)
        return self.schem.block(*(v-a for v,a in zip(p,self.origin)))

def integer(s):
    check(bool(INT_RE.fullmatch(s)),'Invalid integer')
    n=int(s)
    check(-(1<<31)<=n<(1<<31),'Integer out of signed 32-bit range')
    return n

def valid_pos(p):
    x,y,z=p
    check(abs(x)<=WORLD_LIMIT and abs(z)<=WORLD_LIMIT and -64<=y<=319,'Coordinate outside supported world bounds')
    return p

def pos(parts):
    return valid_pos(tuple(integer(s) for s in parts))

def slug(s):
    check(bool(SLUG_RE.fullmatch(s)),'Invalid identifier')
    return s

def parse_plan(raw):
    check(len(raw)<=MAX_PLAN,'Manifest byte cap')
    data=raw.decode('utf-8','strict')
    # Java's UTF-8 readAllLines supports CR, LF and CRLF, not BOM or exotic controls.
    check(not data.startswith('\ufeff'),'BOM not supported by StadiumCore manifest')
    check(not any(ord(c)<32 and c not in '\t\r\n' for c in data),'Manifest control character')
    world=None;seats={};gates=[];gate_pos=set();gate_ids=set();rows=0
    for number,line in enumerate(re.split(r'\r\n|\n|\r',data),1):
        if line.strip(' \t')=='' or line.startswith('#'):continue
        a=line.split('\t')
        try:
            if a[0]=='H' and len(a)==2 and world is None:
                check(bool(WORLD_RE.fullmatch(a[1])),'Invalid world identifier');world=a[1]
            elif a[0]=='R' and len(a)==10 and world is not None:
                rows+=1;check(rows<=MAX_ROWS,'Manifest row cap')
                sector=slug(a[1]);x,y,z=pos(a[2:5]);n,dx,dz=map(integer,a[5:8]);f,carrier=a[8:10]
                check(1<=n<=256 and abs(dx)+abs(dz)==1 and f in DIRECTIONS and carrier in CARRIERS and len(seats)+n<=MAX_SEATS,'Invalid seat row')
                check(dz==0 if f in ('north','south') else dx==0,'Seat row direction incompatible with facing')
                for i in range(n):
                    q=valid_pos((x+i*dx,y,z+i*dz));check(q not in seats,'Duplicate seat coordinate');seats[q]=Seat(sector,q,f,carrier)
            elif a[0]=='G' and len(a)==6 and world is not None:
                sector,gate_id=slug(a[1]),slug(a[2]);q=pos(a[3:6]);key=(sector,gate_id)
                check(len(gates)<MAX_GATES and key not in gate_ids and q not in gate_pos,'Duplicate gate or gate cap')
                gate_ids.add(key);gate_pos.add(q);gates.append(Gate(sector,gate_id,q))
            else:raise ValueError('Invalid H/R/G record, field count or ordering')
        except ValueError as exc:
            raise ValueError(f'Manifest line {number}: {exc}') from None
    check(world is not None and bool(seats) and bool(gates),'Missing world/seats/gates')
    check({s.sector for s in seats.values()}=={g.sector for g in gates},'Gate sectors must exactly match seat sectors')
    check(not gate_pos.intersection(seats),'Gate overlaps seat')
    return Plan(world,seats,gates,rows)

def parse_state(s):
    m=STATE_RE.fullmatch(s);check(m is not None,'Malformed block state')
    p={}
    if m[2] is not None:
        for part in m[2].split(','):
            match=PROP_RE.fullmatch(part)
            check(match is not None and match[1] not in p,'Malformed/duplicate block property')
            p[match[1]]=match[2]
    return m[1],p

def state_reasons(seat,actual):
    carrier,props=parse_state(actual)
    if carrier!=seat.carrier:return ['carrier']
    reasons=[]
    if set(props)-PROPS:reasons.append('unexpected_property')
    for key,expected in seat.expected().items():
        if key not in props:reasons.append('missing_'+key)
        elif props[key]!=expected:reasons.append(key)
    return reasons

def intersects(a,b):
    return all(x<=v and u<=y for x,y,u,v in zip(a.origin,a.end,b.origin,b.end))

def load_tiles(paths,origins):
    check(1<=len(paths)==len(origins)<=MAX_TILES,'Provide one explicit --origin X Y Z for every --schematic (max 64)')
    tiles=[];total_bytes=total_volume=0
    for path,origin in zip(paths,origins):
        q=pos(origin)
        raw=read_bounded(path,MAX_COMPRESSED);total_bytes+=len(raw);check(total_bytes<=MAX_TOTAL_COMPRESSED,'Total compressed/input cap')
        schem=load_schematic(raw);total_volume+=schem.width*schem.height*schem.length
        check(total_volume<=MAX_TOTAL_VOLUME,'Total schematic volume cap')
        tile=Tile(q,schem);valid_pos(tile.end)
        # Validate all palette syntax, not merely those selected by a seat. Missing properties
        # are legitimate for some blocks; they are not accepted for an exact seat carrier.
        for state in schem.palette.values():parse_state(state)
        check(not any(intersects(tile,t) for t in tiles),'Overlapping schematic tiles: export final disjoint snapshots instead')
        tiles.append(tile)
    return tiles,total_volume

def block_at(tiles,p):
    # Out-of-world and outside supplied tiles are unknown, not AIR.
    for tile in tiles:
        if tile.contains(p):return tile.block(p)
    return None

def clearance_reasons(tiles,p,*,gate=False):
    # Coarse voxel check only; actual runtime seat AABB extends slightly into neighboring
    # voxels, and unknown/custom/non-full states must not be interpreted as clear.
    x,y,z=p; reasons=[]
    for step in (0,1) if gate else (1,2):
        b=block_at(tiles,(x,y+step,z))
        if b is None:reasons.append('clearance_outside')
        elif b in AIR:continue
        elif b in SOLID:reasons.append('clearance_solid')
        else:reasons.append('clearance_unknown')
    if gate:
        b=block_at(tiles,(x,y-1,z))
        if b is None:reasons.append('support_outside')
        elif b in AIR:reasons.append('support_air')
        elif b not in SOLID:reasons.append('support_unknown')
    return sorted(set(reasons))

def verify(plan,tiles,volume,*,check_clearance=False,check_gates=False,details=False,example_limit=25):
    seat_counts=Counter();gate_counts=Counter();seat_bad=gate_bad=0;examples=[];sectors=Counter()
    def sample(kind,obj,reasons,actual,expected=None):
        if not details or len(examples)>=example_limit:return
        data={'kind':kind,'sector':obj.sector,'position':list(obj.pos),'reasons':reasons,'actual':actual}
        if expected is not None:data['expected']=expected
        if kind=='gate':data['gate_id']=obj.id
        examples.append(data)
    for seat in plan.seats.values():
        actual=block_at(tiles,seat.pos)
        reasons=['outside_schematic'] if actual is None else state_reasons(seat,actual)
        if seat.pos[1]>317:reasons.append('world_height_headroom')
        if check_clearance and actual is not None:reasons+=clearance_reasons(tiles,seat.pos)
        reasons=list(dict.fromkeys(reasons))
        if reasons:
            seat_bad+=1;seat_counts.update(reasons);sectors[seat.sector]+=1;sample('seat',seat,reasons,actual,seat.state())
    for gate in plan.gates:
        actual=block_at(tiles,gate.pos)
        reasons=['outside_schematic'] if actual is None else clearance_reasons(tiles,gate.pos,gate=True) if check_gates else []
        if reasons:
            gate_bad+=1;gate_counts.update(reasons);sample('gate',gate,reasons,actual)
    result={'status':'MISMATCH' if seat_bad or gate_bad else 'PASS_OFFLINE_EXACT_STATES',
            'tiles':len(tiles),'volume':volume,'rows':plan.rows,'sectors':len({s.sector for s in plan.seats.values()}),
            'seats':len(plan.seats),'seat_mismatches':seat_bad,'seat_reasons':dict(sorted(seat_counts.items())),
            'gates':len(plan.gates),'gate_mismatches':gate_bad,'gate_reasons':dict(sorted(gate_counts.items())),
            'seat_clearance_check':check_clearance,'gate_clearance_check':check_gates,
            'runtime_review_required':True,'certifies_capacity':False}
    if details:
        result['examples']=examples;result['examples_truncated']=seat_bad+gate_bad>len(examples)
        result['seat_mismatches_by_sector']=dict(sorted(sectors.items()))
    return result

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',required=True,type=Path,help='Exact UTF-8 H/R/G TSV StadiumCore manifest')
    parser.add_argument('--schematic',required=True,action='append',type=Path,help='Sponge v2 snapshot tile (repeatable)')
    parser.add_argument('--origin',required=True,action='append',nargs=3,metavar=('X','Y','Z'),help='World minimum corner of corresponding tile (repeatable; NOT clipboard Offset)')
    modes=parser.add_mutually_exclusive_group();modes.add_argument('--details',action='store_true',help='Opt in to mismatch positions and actual states');modes.add_argument('--redacted',action='store_true',help='Default: only aggregate counts, no coordinates')
    parser.add_argument('--check-seat-clearance',action='store_true',help='Additional conservative two overhead voxel test (not runtime AABB)')
    parser.add_argument('--check-gates',action='store_true',help='Interpret gates as feet coordinates: require two AIR cells and explicitly known full cube support')
    parser.add_argument('--max-examples',type=int,default=25,help='Maximum mismatch examples in --details (0–1000)')
    args=parser.parse_args(argv)
    try:
        check(0<=args.max_examples<=1000,'Example cap')
        plan=parse_plan(read_bounded(args.plan,MAX_PLAN));tiles,volume=load_tiles(args.schematic,args.origin)
        result=verify(plan,tiles,volume,check_clearance=args.check_seat_clearance,check_gates=args.check_gates,details=args.details,example_limit=args.max_examples)
        print(json.dumps(result,ensure_ascii=True,indent=2));return 1 if result['status']=='MISMATCH' else 0
    except (OSError,ValueError,TypeError,zlib.error,RecursionError,OverflowError) as exc:
        print(json.dumps({'status':'REJECTED','detail':str(exc) if args.details else 'Invalid/unsupported input; use --details locally for diagnosis'},ensure_ascii=True),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
