"""Read-only NekoMC v34/v35/v36 native texture coverage, evidence-based, not a render test."""
import argparse, ast, collections, hashlib, io, json, re, zipfile
from pathlib import Path
from PIL import Image, ImageChops

PREFIX='assets/minecraft/textures/'
PIN='4c2bf9e253762186ec9d85a4583ace96caa2a82e'
OVERLAYS={27,28,29,30,32,33,34}
VERSIONS=(34,35,36)
PACK_DESCRIPTIONS={34:'NekoMC CEL LUMEN v34 | original torch and lantern lighting art',35:'NekoMC CEL EVERYDAY v35 | 13 original everyday and alchemy icons and cumulative CEL LUMEN',36:'NekoMC CEL CANOPY v36 | original native foliage mosaics'}
PRIORITIES={
 'urban_accessories':['lead','saddle','bucket','water_bucket','milk_bucket','flint_and_steel','name_tag','map','filled_map'],
 'food_and_tableware':['cookie','cake','pumpkin_pie','beetroot_soup','mushroom_stew','rabbit_stew','suspicious_stew','honey_bottle','bowl','sugar'],
 'fictional_alchemy_and_craft':['glass_bottle','experience_bottle','fermented_spider_eye','blaze_powder','glistering_melon_slice','slime_ball','string','leather','feather','rabbit_hide'],
}
def sha(p,algorithm='sha256'):
 h=hashlib.new(algorithm)
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def native_png(n):
 return n.startswith(PREFIX) and n.endswith('.png') and not n.endswith('/.png')
def family(n):
 s=n.removeprefix(PREFIX)
 return 'entity/equipment' if s.startswith('entity/equipment/') else s.split('/')[0]
def pixel(raw):
 with Image.open(io.BytesIO(raw)) as im:
  rgba=im.convert('RGBA');return rgba.size,rgba.tobytes()
def equal(a,b):return a==b or pixel(a)==pixel(b)
def unique_names(z):
 names=z.namelist()
 if len(names)!=len(set(names)):raise ValueError('duplicate ZIP entries')
 return set(names)
def qa(source,v):
 return json.loads((source/f'v{v:02}/QA-v{v:02}.json').read_text(encoding='utf-8-sig'))
def literal(source,v,key):
 # Only literal names/keys, never import or execute a generator.
 tree=ast.parse((source/f'v{v:02}/build_v{v:02}.py').read_text(encoding='utf-8-sig'))
 for node in tree.body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==key for t in node.targets):
   return ast.literal_eval(node.value)
 raise ValueError(f'No static {key} in v{v}')
def paths(ids,fam='item'):
 return {f'{PREFIX}{fam}/{i}.png' for i in ids}
def overlay_matches(z,pack,natives):
 names=unique_names(z); pnames=unique_names(pack)
 candidates={n for n in names if native_png(n)}
 good={n for n in candidates&natives if n in pnames and equal(z.read(n),pack.read(n))}
 return candidates,good

CANOPY_NAMES='acacia azalea birch cherry dark_oak flowering_azalea jungle mangrove oak orange_poplar pale_oak red_poplar spruce yellow_poplar'.split()
CANOPY_TARGETS={PREFIX+'block/'+n+'_leaves.png' for n in CANOPY_NAMES}
def canopy_match(original,native,final):
 """Canonical original RGB only; actual opacity always from legal native local PNG."""
 with Image.open(io.BytesIO(original)) as o,Image.open(io.BytesIO(native)) as n,Image.open(io.BytesIO(final)) as f:
  if o.mode!='RGB' or o.size!=(64,64) or f.size!=o.size:return False
  alpha=n.convert('RGBA').getchannel('A').resize(o.size,Image.Resampling.NEAREST)
  rgba=f.convert('RGBA')
  if ImageChops.difference(alpha,rgba.getchannel('A')).getbbox() is not None:return False
  # The RGB behind fully transparent pixels is not visible and can be zero.
  visible=alpha.point(lambda x:255 if x else 0)
  return ImageChops.multiply(ImageChops.difference(o,rgba.convert('RGB')),visible.convert('RGB')).getbbox() is None

def overlay_paths(src,v):
 if v==36:
  path=src/'v36/CEL-CANOPY-v36-Original-RGB.zip'
  if not path.is_file():raise ValueError('missing v36 canonical RGB overlay')
  return [path]
 if v==35:
  path=src/'v35/CEL-EVERYDAY-v35-Original-Icons.zip'
  if not path.is_file():raise ValueError('missing v35 original overlay')
  return [path]
 return list((src/f'v{v:02}').glob('CEL-*.zip'))

def overlay_stage(src,v,pack,natives,native=None):
 overlays=overlay_paths(src,v)
 if len(overlays)!=1:raise ValueError(f'expected unique original overlay v{v}')
 with zipfile.ZipFile(overlays[0]) as z:
  if v==36:
   candidates=unique_names(z)
   if candidates!=CANOPY_TARGETS:raise ValueError('v36 canonical 14 targets mismatch')
   if native is None:raise ValueError('v36 requires native local alpha')
   pnames=unique_names(pack)
   good={n for n in candidates&natives if n in pnames and canopy_match(z.read(n),native.read(n),pack.read(n))}
   return good,{'overlay_targets':len(candidates),'overlay_visible_rgb_native_alpha_matches':len(good),'overlay_unverified':len(candidates-good),'proof_scope':'canonical RGB64 visible pixels and exact native alpha nearest; not full RGBA overlay equality'}
  candidates,good=overlay_matches(z,pack,natives)
  metrics={'overlay_targets':len(candidates),'overlay_byte_matches':sum(z.read(n)==pack.read(n) for n in good),'overlay_pixel_matches':len(good),'overlay_unverified':len(candidates-good)}
 return good,metrics

def evidence(src,native,pack,natives,version=34):
 result=collections.defaultdict(list); summary={}
 def record(v,targets,kind,proof):
  targets=set(targets)
  hits=targets & natives
  # Native-specific evidence excludes custom assets and never guesses missing paths.
  verified={n for n in hits if n in pack.namelist() and not equal(native.read(n),pack.read(n))}
  for n in verified:result[n].append((v,kind))
  summary[str(v)]=summary.get(str(v),[])+[{'kind':kind,'proof':proof,'native_targets':len(hits),'verified':len(verified),'non_native_or_unmatched':len(targets-hits),'not_verified':len(hits-verified)}]
  return verified
 # v08 source target loops, original masters, count from QA; v21 is a later correction.
 v=8;q=qa(src,v);tiers=literal(src,v,'PALETTES');tools=literal(src,v,'TOOL_TYPES')
 ids={f'{a}_{b}' for a in tiers for b in tools}|{'shears'}
 if q['36_tool_icons']!='PASS' or len(ids)!=36:raise ValueError('v08 target QA mismatch')
 record(v,paths(ids),'directed_art','source literal loops + per-stage QA + final changed pixel')
 # v10 original master icon fitting vs UV-safe recoloring of existing equipment.
 v=10;q=qa(src,v);mats=literal(src,v,'PALETTES');parts=literal(src,v,'PARTS')
 ids={f'{m}_{p}' for m in mats for p in parts}; equip={f'{PREFIX}entity/equipment/{layer}/{"gold" if m=="golden" else m}.png' for m in mats for layer in ('humanoid','humanoid_baby','humanoid_leggings','horse_body','nautilus_body')}
 if len(ids)!=q['armor_icons'] or len(equip&natives)!=q['equipment_layers']:raise ValueError('v10 target QA mismatch')
 record(v,paths(ids),'directed_art','source literal loops + QA + final changed pixel')
 record(v,equip&natives,'targeted_finish','source layer loop + QA + final changed pixel')
 for v,key,field,fam,kind in [(14,'assets','asset',None,'targeted_finish'),(16,'icons','id','item','directed_art'),(18,'icons','id','item','directed_art'),(19,'sprites','id','particle','directed_art'),(21,'items','item','item','orientation_finish'),(23,'checks','name',None,'directed_art'),(24,'checks','name',None,'directed_art')]:
  rows=qa(src,v)[key]; ids=[r[field] for r in rows];targets=paths(ids,fam) if fam else set(ids)
  if len(targets)!=len(rows):raise ValueError(f'duplicate QA targets v{v}')
  record(v,targets,kind,'per-stage exact QA target + final changed pixel')
 for v in sorted(OVERLAYS|({35} if version>=35 else set())|({36} if version==36 else set())):
  good,metrics=overlay_stage(src,v,pack,natives,native)
  if v==35:
   q=qa(src,35)
   if q.get('version')!=35 or q.get('everyday_icons')!=13 or metrics['overlay_targets']!=13:raise ValueError('v35 overlay/QA target mismatch')
  if v==36:
   q=qa(src,36)
   if q.get('version')!=36 or q.get('leaves')!=14 or q.get('rgb_originals')!=14:raise ValueError('v36 QA target mismatch')
  record(v,good,'directed_art','canonical RGB64 visible pixels + exact native alpha nearest' if v==36 else 'original overlay exact native path + decoded RGBA equality')
  summary[str(v)][-1].update(metrics)
 # v25/v26/v31 original additions/custom alias and particle bindings are not native PNG redrawing.
 return result,summary
def priority_candidates(native,natives,known):
 rows={}
 for category,ids in PRIORITIES.items():
  accepted=[]
  for i in ids:
   tex=f'{PREFIX}item/{i}.png'
   if tex not in natives or tex in known or tex+'.mcmeta' in native.namelist():continue
   try:
    m=json.loads(native.read(f'assets/minecraft/models/item/{i}.json'));d=json.loads(native.read(f'assets/minecraft/items/{i}.json'))['model']
   except (KeyError,ValueError):continue
   parent=m.get('parent','').removeprefix('minecraft:');layer=m.get('textures',{})
   # Deliberately reject tint/multi-layer/conditional/shared texture IDs.
   if parent=='item/generated' and set(layer)=={'layer0'} and layer['layer0'].removeprefix('minecraft:')==f'item/{i}' and d.get('type')=='minecraft:model' and d.get('model','').removeprefix('minecraft:')==f'item/{i}' and not d.get('tints'):accepted.append(i)
  rows[category]=accepted
 return rows
def creature_scope(src,natives):
 # Read the literal string and mapping used by v07 species loop, no imports.
 base=src/'v07'
 tree=ast.parse((base/'build_ink.py').read_text(encoding='utf-8-sig'))
 assignment=next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SPECIES' for t in n.targets))
 names=set(ast.literal_eval(assignment.args[0].func.value).split())
 tree=ast.parse((base/'render_animals.py').read_text(encoding='utf-8-sig'))
 names.update(next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FAMILIES' for t in n.targets)))
 return {n for n in natives if family(n)=='entity' and len(n.removeprefix(PREFIX).split('/'))>2 and n.removeprefix(PREFIX).split('/')[1] in names}
def pixel_class(raw,final):
 if final is None:return 'absent_fallback'
 if raw==final:return 'present_unchanged_bytes'
 if equal(raw,final):return 'present_identical_rgba_different_bytes'
 return 'present_modified_rgba'
def audit(native,pack,src,version=34):
 if version not in VERSIONS:raise ValueError("unsupported fixed version")
 nn=unique_names(native);pn=unique_names(pack);natives={n for n in nn if native_png(n)}
 known,stages=evidence(src,native,pack,natives,version)
 creature=creature_scope(src,natives)
 counts=collections.defaultdict(collections.Counter); hashes=set()
 for n in sorted(natives):
  f=family(n);c=counts[f];c['inventory']+=1
  raw=native.read(n); hashes.add(hashlib.sha256(raw).digest())
  final=pack.read(n) if n in pn else None
  category=pixel_class(raw,final);c[category]+=1
  if final is not None and raw!=final:c['changed_bytes']+=1
  if category!='present_modified_rgba':continue
  if n in known:
   kinds={k for _,k in known[n]}
   if 'directed_art' in kinds:c['directed_art']+=1
   elif 'targeted_finish' in kinds:c['targeted_finish']+=1
   else:c['orientation_only']+=1
  elif n in creature:
   c['v07_creature_uv_pipeline']+=1
  elif f in ('block','item','particle'):
   c['v07_general_pipeline_no_later_proof']+=1
  else:c['changed_unknown_provenance']+=1
 keys=['inventory','changed_bytes','absent_fallback','present_unchanged_bytes','present_identical_rgba_different_bytes','present_modified_rgba','directed_art','targeted_finish','orientation_only','v07_general_pipeline_no_later_proof','v07_creature_uv_pipeline','changed_unknown_provenance']
 totals=collections.Counter()
 for c in counts.values():totals.update(c)
 return {'families':{f:{k:c[k] for k in keys} for f,c in sorted(counts.items())},'totals':{k:totals[k] for k in keys},'unique_native_binary_contents':len(hashes),'stage_evidence':stages,'priority_candidates':priority_candidates(native,natives,known),'native_path_evidence_overlap':sum(len(v)>1 for v in known.values()),'native_custom_aliases_counted':0}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--client',required=True,type=Path);p.add_argument('--pack',required=True,type=Path);p.add_argument('--source',required=True,type=Path);p.add_argument('--version',type=int,choices=VERSIONS,default=34);p.add_argument('--expected-pack-sha256',help='externally verified matching version hash only');a=p.parse_args()
 if sha(a.client,'sha1')!=PIN:raise SystemExit('Client SHA1 does not match verified 26.4')
 expected=a.expected_pack_sha256 or qa(a.source,a.version)['pack_sha256'];actual=sha(a.pack)
 if not re.fullmatch(r'[0-9a-f]{64}',expected) or actual!=expected:raise SystemExit(f'Pack SHA256 does not match verified v{a.version}')
 with zipfile.ZipFile(a.client) as native,zipfile.ZipFile(a.pack) as pack:
  meta=json.loads(pack.read('pack.mcmeta'))['pack']
  if meta.get('description')!=PACK_DESCRIPTIONS.get(a.version) or meta.get('min_format')!=104 or meta.get('max_format')!=104:raise SystemExit(f'Pack metadata does not match v{a.version}')
  r=audit(native,pack,a.source,a.version)
 r.update(client_sha1=PIN,pack_sha256=actual,pack_pin=f'external_verified_v{a.version}' if a.expected_pack_sha256 else f'stage_qa_v{a.version}',status='PASS_READ_ONLY',runtime_visual='not evaluated')
 print(json.dumps(r,indent=2,sort_keys=True))
if __name__=='__main__':main()
