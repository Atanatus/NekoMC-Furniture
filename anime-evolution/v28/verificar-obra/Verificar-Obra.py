"""Read-only preflight for a SHA-pinned CityWorks catalogue. Python 3.10+ stdlib."""
from dataclasses import dataclass
from pathlib import Path
import argparse, hashlib, json, math, re, sys, zipfile

CATALOG_SHA = '8b92a3dcb79615b9c3d0b544eaf10d27af5b1290a84002ef20a02f2806e1e118'
SLUG = re.compile(r'[a-z0-9][a-z0-9_-]{0,80}')
WORLD = re.compile(r'[A-Za-z0-9_.-]{1,100}')
BLOCK = re.compile(r'minecraft:[a-z0-9_]+(?:\[[a-z0-9_=,.-]+\])?')
PROPERTY = re.compile(r'[a-z0-9_]+=[a-z0-9_.-]+')
AIR = {'minecraft:air', 'minecraft:cave_air', 'minecraft:void_air'}
EXCLUDED = {
 'boveda_moderna':'vault', 'puerta_corredera_5x4':'sliding door', 'seg_puerta_5x4':'secure sliding door',
 'lavabo_puerta_hombres':'bathroom door', 'lavabo_puerta_mujeres':'bathroom door', 'detector_metales':'detector',
 'seg_panel_acceso':'security device', 'seg_panel_salida':'security device', 'seg_ordenador':'security device',
 'puerto_faro_esfera':'animated lighthouse', 'urban_bolardo_retractil':'retractable bollard',
}
METALS = {'grafito','titanio','blindada','perforada','rejilla','lamas','bronce','inox', *('puerto_'+x for x in ('rojo_oxido','azul_marino','azul_petroleo','turquesa','verde_bosque','verde_oliva','amarillo','naranja','burdeos','gris','arena','blanco'))}
VEHICLES = {'puerto_coupe','jdm_kairo_cobalto','jdm_kairo_lima','jdm_kairo_fucsia', *('transporte_'+x for x in ('servicio_patrulla','servicio_interceptor','compacto_miga','sedan_vega','suv_atlas','muscle_trueno','clasico_aurora','super_vortex','todoterreno_cumbre','furgoneta_prisma','moto_centella','bicicleta_brisa','avion_azur','helicoptero_cirrus','submarino_nautilus','lancha_rafaga','barca_horizonte'))}

@dataclass(frozen=True)
class Spec:
    mode: str
    lo: tuple[float,float,float]
    hi: tuple[float,float,float]

def sha_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''): digest.update(chunk)
    return digest.hexdigest()

def specs_from_jar(path):
    if sha_file(path) != CATALOG_SHA: raise ValueError('Catalog SHA256 mismatch; no compatibility assumed')
    with zipfile.ZipFile(path) as jar:
        text = jar.read('catalog.tsv').decode('utf-8')
    result = {}
    for row in text.splitlines():
        if not row.strip(): continue
        a = row.split('\t')
        if len(a)!=12 or a[0] in result: raise ValueError('Unexpected catalogue row')
        vals = tuple(map(float,a[4:10]))
        if not all(map(math.isfinite,vals)): raise ValueError('Non-finite catalogue dimensions')
        result[a[0]]=Spec(a[3], vals[:3],vals[3:])
    return result

def exclusion(id, spec):
    # Furniture$2.allowed on the pinned build; known catalogue utileria prefix is
    # metro_utileria_ and no such ID is a member of Furniture.PLANTS.
    if id in EXCLUDED: return EXCLUDED[id]
    if id.startswith('trampilla_metal_') and id.removeprefix('trampilla_metal_') in METALS: return 'dynamic hatch'
    if id in VEHICLES: return 'vehicle'
    if id.startswith('vial_semaforo_'): return 'traffic signal'
    if id.startswith('metro_utileria_'): return 'roleplay prop'
    if spec.mode not in ('floor','ceiling'): return 'unsupported placement mode: '+spec.mode
    return None

def integer(s):
    if not re.fullmatch(r'[+-]?[0-9]+',s): raise ValueError('invalid integer')
    x=int(s)
    if not -2147483648<=x<=2147483647: raise ValueError('integer outside Java int range')
    return x

def pos(a,i):return tuple(integer(v) for v in a[i:i+3])
def contains(bounds,p):return all(a<=v<=b for a,v,b in zip(bounds[0],p,bounds[1]))
def chunk_count(bounds):
    lo,hi=bounds
    return (hi[0]//16-lo[0]//16+1)*(hi[2]//16-lo[2]//16+1)
def material(state):return state.split('[',1)[0]
def block(s):
    if len(s)>280 or not BLOCK.fullmatch(s):raise ValueError('invalid block-state format')
    # Stricter than Java regex alone; reject malformed/duplicate properties.
    if '[' in s:
        fields=s.split('[',1)[1][:-1].split(',')
        if any(not PROPERTY.fullmatch(f) for f in fields):raise ValueError('invalid block property syntax')
        names=[f.split('=',1)[0] for f in fields]
        if len(names)!=len(set(names)):raise ValueError('duplicate block property')
    return s

def footprint(spec,anchor,turn):
    lo,hi=spec.lo,spec.hi
    x0,x1=math.floor(lo[0]/16),math.ceil(hi[0]/16)-1
    z0,z1=math.floor(lo[2]/16),math.ceil(hi[2]/16)-1
    y1=max(0,math.ceil(hi[1]/16)-1)
    size=max(0,x1-x0+1)*max(0,z1-z0+1)*(y1+1)
    if not 1<=size<=128:raise ValueError('empty or >128-cell footprint')
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            rx,rz=((x,z),(-z,x),(-x,-z),(z,-x))[turn]
            for y in range(y1+1):yield(anchor[0]+rx,anchor[1]+y,anchor[2]+rz)

def validate(text,catalog, include_details=True):
    bounds=None; edits={}; anchors={}; issues=[]; reserved={}; counts={'blocks':0,'pieces':0,'chunks':0,'footprint_cells':0}
    def issue(line,code,detail):
        r={'line':line,'code':code}
        if include_details:r['detail']=detail
        if len(issues)<4096 or code in ('HEADER','CHUNK_CAP','BLOCK_CAP','PIECE_CAP'):issues.append(r)
        elif len(issues)==4096:issues.append({'line':0,'code':'DIAGNOSTIC_LIMIT'})
    # Java Files.readAllLines recognizes CR/LF only; avoid additional Unicode splitting.
    for ln,row in enumerate(re.split(r'\r\n|\n|\r',text),1):
        if not row.strip() or row.startswith('#'):continue
        a=row.split('\t');kind=a[0]
        try:
            if kind=='H' and len(a)==8 and bounds is None:
                if not WORLD.fullmatch(a[1]):raise ValueError('invalid world')
                lo,hi=pos(a,2),pos(a,5)
                if not all(0<=b-v<=cap for v,b,cap in zip(lo,hi,(256,160,256))) or lo[1]<-64 or hi[1]>319 or min(lo[0],lo[2])<-29999984 or max(hi[0],hi[2])>29999984:raise ValueError('invalid parcel bounds')
                bounds=(lo,hi);counts['chunks']=chunk_count(bounds)
                if counts['chunks']>24:issue(ln,'CHUNK_CAP','parcel spans more than 24 chunks')
            elif kind=='B' and len(a)==6 and bounds is not None:
                counts['blocks']+=1
                if counts['blocks']>18000:continue
                p=pos(a,1);old,new=block(a[4]),block(a[5])
                if not contains(bounds,p):raise ValueError('block outside parcel')
                if p in edits:raise ValueError('duplicate block edit')
                edits[p]=(old,new,ln)
            elif kind=='F' and len(a)==6 and bounds is not None:
                counts['pieces']+=1
                if counts['pieces']>180:continue
                id,p,r=a[1],pos(a,2),integer(a[5])
                if not SLUG.fullmatch(id) or not contains(bounds,p) or r not in range(4):raise ValueError('invalid furniture ID, anchor or rotation')
                if p in anchors:raise ValueError('duplicate furniture anchor')
                anchors[p]=(id,r,ln)
            else:raise ValueError('invalid row or header ordering')
        except ValueError as ex:issue(ln,'ROW',str(ex))
    if bounds is None:issue(0,'HEADER','missing valid header')
    if counts['blocks']>18000:issue(0,'BLOCK_CAP','more than 18000 edits')
    if counts['pieces']>180:issue(0,'PIECE_CAP','more than 180 furniture pieces')
    for p,(id,r,ln) in anchors.items():
        spec=catalog.get(id)
        if spec is None:issue(ln,'UNKNOWN_ID',id);continue
        why=exclusion(id,spec)
        if why:issue(ln,'ADAPTER_REJECT',id+': '+why+'; separate manual placement, no substitution');continue
        try:cells=list(footprint(spec,p,r))
        except ValueError as ex:issue(ln,'FOOTPRINT',str(ex));continue
        max_y=max(c[1] for c in cells)
        for c in cells:
            counts['footprint_cells']+=1
            if not contains(bounds,c):issue(ln,'FOOTPRINT_OUTSIDE',str(c))
            if c in reserved:issue(ln,'FOOTPRINT_OVERLAP',str(c)+' overlaps line '+str(reserved[c]))
            else:reserved[c]=ln
            if c in edits and material(edits[c][1]) not in AIR:issue(ln,'NEW_FURNITURE_CONFLICT',str(c)+' non-air replacement at line '+str(edits[c][2]))
            if (spec.mode=='floor' and c[1]==p[1]) or (spec.mode=='ceiling' and c[1]==max_y):
                support=(c[0],c[1]+(1 if spec.mode=='ceiling' else -1),c[2])
                if support in edits and material(edits[support][1]) in AIR:issue(ln,'NEW_SUPPORT_REMOVED',str(support)+' becomes air at line '+str(edits[support][2]))
    return {'status':'PASS_STATIC_ONLY' if not issues else 'FAIL_STATIC','counts':counts,'issues':issues}

def check_file(path,catalog,details=True):
    if not path.is_file() or path.stat().st_size>3_000_000:raise ValueError('missing plan or >3 MB')
    if path.suffix!='.tsv' or not SLUG.fullmatch(path.stem):raise ValueError('invalid CityWorks plan filename')
    return validate(path.read_bytes().decode('utf-8'),catalog,details)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--catalog',type=Path,required=True);p.add_argument('plans',nargs='*',type=Path);p.add_argument('--redacted',action='store_true',help='counts/codes only, no plan names, lines, coordinates or IDs');p.add_argument('--list-excluded',action='store_true',help='show actual catalogue entries blocked by adapter')
    args=p.parse_args()
    try:
        cat=specs_from_jar(args.catalog)
        if args.list_excluded:
            rejected={id:reason for id,spec in cat.items() if (reason:=exclusion(id,spec))}
            print(json.dumps({'catalog_sha256':CATALOG_SHA,'excluded':rejected},indent=2));return 0
        if not args.plans:p.error('provide one or more TSV plans')
        results=[]
        for path in args.plans:
            try:r=check_file(path,cat,not args.redacted)
            except (ValueError,OSError) as exc:r={'status':'FAIL_STATIC','counts':{},'issues':[{'code':'FILE',**({} if args.redacted else {'detail':str(exc)})}]}
            if args.redacted:
                codes={}
                for i in r.pop('issues'):codes[i['code']]=codes.get(i['code'],0)+1
                r['issue_counts']=codes
            else:r['plan']=path.name
            results.append(r)
        print(json.dumps({'catalog_sha256':CATALOG_SHA,'runtime_review_required':True,'plans':results},indent=2));return 0 if all(r['status']=='PASS_STATIC_ONLY' for r in results) else 1
    except (ValueError,OSError,zipfile.BadZipFile,KeyError) as exc:
        print(json.dumps({'status':'CATALOG_REJECTED','detail':'catalogue rejected' if args.redacted else str(exc)}),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
