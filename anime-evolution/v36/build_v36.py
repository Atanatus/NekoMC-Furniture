"""CEL CANOPY v36: original opaque RGB foliage art; alpha is read from the authorized local client only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
import argparse,copy,hashlib,io,json,math,random,zipfile,collections
if not __debug__:raise RuntimeError('QA assertions required')
P='assets/minecraft/'
# Species structure: morphology, layer density, typical length,width, palette. Tinted foliage is neutral RGB.
G=lambda *v:tuple((x,x,x) for x in v)
S={
 'acacia':('compound',37,10,4,G(104,135,171,205,235)),
 'azalea':('oval',25,16,10,('#30452c','#436438','#648447','#90aa54','#c3ce78')),
 'birch':('triangle',22,15,10,G(88,117,151,185,224)),
 'cherry':('petal',28,14,9,('#a7798c','#d198b1','#edb4cc','#f9d1df','#fff4eb')),
 'dark_oak':('lobed',19,21,14,G(80,115,151,186,225)),
 'flowering_azalea':('oval',22,15,9,('#344a2a','#4d6937','#71934b','#9db65e','#d1d981')),
 'jungle':('lance',22,22,10,G(90,132,169,208,239)),
 'mangrove':('oval',22,19,10,G(81,112,148,181,219)),
 'oak':('lobed',23,17,11,G(98,135,171,207,238)),
 'orange_poplar':('heart',25,16,11,('#713123','#a64a1f','#d66b25','#efa03c','#ffcc67')),
 'pale_oak':('lobed',21,19,13,('#404b48','#5e6d69','#87948b','#a8b2a1','#d3dbca')),
 'red_poplar':('heart',25,16,11,('#501e29','#7f242c','#ad3930','#d15b3c','#fca36c')),
 'spruce':('needle',23,21,10,G(76,108,151,184,220)),
 'yellow_poplar':('heart',25,16,11,('#765526','#b27d25','#daa634','#f6cc50','#ffe98b'))}
TINTED={'acacia','birch','dark_oak','jungle','mangrove','oak','spruce'}
# Explicit original analytic outlines in normalized leaf coordinates, tip at +x.
SH={'oval':[(-1,0),(-.78,-.63),(-.25,-1),(.38,-.79),(.78,-.40),(1,0),(.78,.40),(.38,.79),(-.25,1),(-.78,.63)],
 'lance':[(-1,0),(-.54,-.54),(.02,-.88),(.58,-.54),(1,0),(.56,.48),(.02,.88),(-.54,.48)],
 'triangle':[(-.9,0),(-.7,-.44),(-.85,-.80),(-.42,-.94),(-.05,-.76),(.16,-.51),(.46,-.34),(1,0),(.46,.34),(.16,.51),(-.05,.76),(-.42,.94),(-.85,.80),(-.7,.44)],
 'lobed':[(-1,0),(-.81,-.44),(-.79,-.75),(-.38,-.98),(-.17,-.53),(.02,-.83),(.25,-.9),(.45,-.48),(.63,-.58),(1,0),(.63,.58),(.45,.48),(.25,.9),(.02,.83),(-.17,.53),(-.38,.98),(-.79,.75),(-.81,.44)],
 'heart':[(-.9,0),(-1,-.38),(-.78,-.76),(-.37,-1),(.19,-.78),(.58,-.43),(1,0),(.58,.43),(.19,.78),(-.37,1),(-.78,.76),(-1,.38)],
 'petal':[(-1,0),(-.75,-.5),(-.25,-.93),(.35,-.96),(.80,-.57),(.89,-.12),(.72,0),(.89,.12),(.80,.57),(.35,.96),(-.25,.93),(-.75,.5)]}

def draw_tile(name):
 morph,n,L,W,pal=S[name];rng=random.Random('NEKOMC-CANOPY-v36:'+name);im=Image.new('RGB',(320,320),pal[0]);d=ImageDraw.Draw(im)
 # Paint toroidally, every design operation repeated over 5x5 and clipped at outer canvas.
 def poly(points,c):
  for i in range(-1,6):
   for j in range(-1,6):d.polygon([(round(x+64*i),round(y+64*j)) for x,y in points],fill=c)
 def line(points,c,w=1):
  for i in range(-1,6):
   for j in range(-1,6):d.line([(round(x+64*i),round(y+64*j)) for x,y in points],fill=c,width=w,joint='curve')
 def transform(shape,cx,cy,angle,ln,wd,s=1,shift=(0,0)):
  ca,sa=math.cos(angle),math.sin(angle);return [(cx+shift[0]+(x*ln*ca-y*wd*sa)*s/2,cy+shift[1]+(x*ln*sa+y*wd*ca)*s/2) for x,y in shape]
 def leaf(cx,cy,a,ln,wd,shape,rank):
  outline=SH[shape];tr=lambda ps,s=1,shift=(0,0):transform(ps,cx,cy,a,ln,wd,s,shift)
  # Selective contact shadow falls to lower right, not a simultaneous uniform black outline.
  poly(tr(outline,1,(1.0,1.3)),pal[0]);poly(tr(outline),pal[max(1,rank-1)])
  # Larger graphic lit plane with irregular cut boundary; right edge retains darker underside.
  plane=[(-.86,-.04),(-.61,-.51),(-.19,-.73),(.25,-.54),(.73,-.19),(.95,0),(.43,.11),(.02,.24),(-.48,.21)]
  # For scalloped leaves keep the inset inside lobe geometry; no spill through outline.
  poly(tr(plane,.89,(-.2,-.25)),pal[rank]);
  if ln>=11:
   line(tr([(-.63,0),(-.15,-.04),(.35,-.04),(.83,0)]),pal[min(4,rank+1)],1)
   if wd>=8 and shape not in ('petal',):
    line(tr([(-.25,-.01),(-.39,-.43)]),pal[min(4,rank+1)],1)
    line(tr([(.18,-.02),(.03,.34)]),pal[max(0,rank-1)],1)
  else:poly(tr([(-.55,-.25),(-.20,-.61),(.25,-.45),(.45,-.12),(-.25,.02)],.75),pal[min(4,rank+1)])
 def needle(cx,cy,a,ln,wd,rank):
  tr=lambda ps:transform(ps,cx,cy,a,ln,wd)
  poly(tr([(-1,0),(-.7,-.42),(-.45,-.91),(-.09,-.60),(.05,-.97),(.4,-.54),(1,0),(.45,.48),(.10,.96),(-.09,.61),(-.53,.81)]),pal[1])
  line(tr([(-.92,0),(.95,0)]),pal[rank],2)
  for u in (-.6,-.25,.1,.45):
   line(tr([(u,0),(u-.32,-.80+max(0,u)*.35)]),pal[rank],1);line(tr([(u,0),(u-.24,.62-max(0,u)*.28)]),pal[max(1,rank-1)],1)
  line(tr([(-.25,-.04),(.68,-.07)]),pal[min(4,rank+1)],1)
 # Broad overlapping background shadows, then individually recognizable species silhouettes.
 for j in range(10):
  cx=rng.uniform(0,64);cy=rng.uniform(0,64);a=rng.uniform(0,math.tau)
  poly(transform(SH['oval'],cx,cy,a,24,17),pal[1])
 # Jittered strata prevents a visual grid without white noise. Additional leaf axes use deterministic local randomness.
 grid=math.ceil(math.sqrt(n));positions=[((i%grid+.5)*64/grid+rng.uniform(-4,4),(i//grid+.5)*64/grid+rng.uniform(-4,4)) for i in range(grid*grid)];rng.shuffle(positions)
 for idx,(cx,cy) in enumerate(positions[:n]):
  a=rng.uniform(0,math.tau);ln=L*rng.uniform(.78,1.28);wd=W*rng.uniform(.8,1.15);rank=rng.choice((2,2,3,3,4))
  if morph=='needle':needle(cx,cy,a,ln,wd,rank)
  elif morph=='compound':
   ca,sa=math.cos(a),math.sin(a);line([(cx-ca*ln*.55,cy-sa*ln*.55),(cx+ca*ln*.55,cy+sa*ln*.55)],pal[2],1)
   for t in (-.33,.06,.42):
    for side in (-1,1):leaf(cx+t*ln*ca-side*sa*2,cy+t*ln*sa+side*ca*2,a+side*.9,ln*.69,wd*1.12,'oval',rank)
  else:leaf(cx,cy,a,ln,wd,morph,rank)
 # Flowered species: recognizable azalea flower clusters separate from ordinary azalea; no detached alpha or native flowers.
 if name=='flowering_azalea':
  for cx,cy in ((10,11),(37,25),(52,50),(20,52),(62,8)):
   for k in range(5):
    a=k*math.tau/5
    poly(transform(SH['petal'],cx+math.cos(a)*3.0,cy+math.sin(a)*3.0,a,7,5),'#d985ad');poly(transform(SH['petal'],cx+math.cos(a)*3.0,cy+math.sin(a)*3.0,a,5,3),'#f4b4c8')
   poly([(cx-1.6,cy),(cx,cy-1.6),(cx+1.6,cy),(cx,cy+1.6)],'#ffe1bd')
 if name=='cherry':
  for cx,cy in ((9,8),(37,30),(57,49),(21,54)):
   for k in range(5):
    a=k*math.tau/5;poly(transform(SH['petal'],cx+math.cos(a)*2.5,cy+math.sin(a)*2.5,a,6,4),pal[4])
   poly([(cx-1,cy),(cx,cy-1),(cx+1,cy),(cx,cy+1)],pal[1])
 tile=im.crop((128,128,192,192));assert all(im.crop((x,y,x+64,y+64)).tobytes()==tile.tobytes() for x in (64,128,192) for y in (64,128,192)),name
 return tile

def renders():return {P+'textures/block/'+n+'_leaves.png':draw_tile(n) for n in S}
def png(i):
 b=io.BytesIO();i.save(b,format='PNG',optimize=True);return b.getvalue()
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def canonical(images):
 codes={k:png(i) for k,i in images.items()};p=Path(__file__).with_name('CEL-CANOPY-v36-Original-RGB.zip')
 if p.is_file():
  with zipfile.ZipFile(p) as z:assert z.testzip() is None and set(z.namelist())==set(codes);codes={k:z.read(k) for k in codes}
  for k,i in images.items():
   q=Image.open(io.BytesIO(codes[k]));assert q.mode=='RGB' and q.size==(64,64) and q.tobytes()==i.tobytes(),k
 return codes

def save_canonical(path):
 codes=canonical(renders())
 with zipfile.ZipFile(path,'x') as z:
  for k,b in sorted(codes.items()):
   i=zipfile.ZipInfo(k,(2026,12,26,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)

def seam(i):
 # Compare periodic boundary color variation with within-tile variation, all 3 channels.
 px=i.load();dist=lambda a,b:sum(abs(x-y) for x,y in zip(a,b))/3
 cross=sum(dist(px[0,y],px[63,y]) for y in range(64))+sum(dist(px[x,0],px[x,63]) for x in range(64));inner=sum(dist(px[x,y],px[x+1,y]) for y in range(64) for x in range(63))+sum(dist(px[x,y],px[x,y+1]) for x in range(64) for y in range(63))
 return round(cross/128,4),round(inner/(2*64*63),4)

def preview(images,masks,tints,path):
 p=Image.new('RGB',(1170,1610),'#293542');d=ImageDraw.Draw(p)
 try:font=ImageFont.truetype('DejaVuSans.ttf',20);small=ImageFont.truetype('DejaVuSans.ttf',13)
 except OSError:font=small=ImageFont.load_default()
 d.text((12,8),'NEKOMC / CEL CANOPY v36 — 3×3 tiling / simulated native item tint (not gameplay)',fill='white',font=font)
 for j,(k,i) in enumerate(images.items()):
  n=Path(k).stem.removesuffix('_leaves');x=j%2*585+8;y=j//2*222+42;d.rounded_rectangle((x,y,x+570,y+213),8,fill='#435161');d.text((x+8,y+5),n.replace('_',' ')+' / '+('neutral RGB + simulated tint' if n in TINTED else 'intrinsic RGB'),fill='white',font=small)
  q=i.copy();t=tints.get(n)
  if t:q=ImageChops.multiply(q,Image.new('RGB',q.size,t))
  q.putalpha(masks[k]);tile=q.resize((56,56),Image.Resampling.NEAREST)
  for f,c in enumerate(('#d8d1b8','#142b37')):
   xx=x+8+f*179;d.rectangle((xx,y+28,xx+167,y+195),fill=c)
   for a in range(3):
    for b in range(3):p.paste(tile,(xx+a*56,y+28+b*56),tile)
  # Opaque canonical art is shown separately; alpha holes are only installed locally.
  p.paste(i.resize((128,128),Image.Resampling.NEAREST),(x+380,y+36));d.text((x+379,y+173),'opaque RGB original',fill='white',font=small)
 p.save(path)

def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha.lower()
 images=renders();codes=canonical(images);checks=[];masks={};tints={};repl={}
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  def eff(k):return s.read(k) if k in names else n.read(k)
  models=[]
  for k,i in images.items():
   assert k in names&nn;name=Path(k).stem;family=name.removesuffix('_leaves');orig=Image.open(io.BytesIO(n.read(k))).convert('RGBA');old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');assert orig.size==(16,16) and old.size==i.size==(64,64) and i.mode=='RGB'
   alpha=orig.getchannel('A').resize(i.size,Image.Resampling.NEAREST);assert alpha.tobytes()==old.getchannel('A').tobytes() and set(alpha.tobytes())=={0,255},k
   mk=k+'.mcmeta';assert mk in names&nn and eff(mk)==n.read(mk) and json.loads(eff(mk))=={'texture':{'mipmap_strategy':'dark_cutout'}},k
   for p in (P+'models/block/'+name+'.json',P+'items/'+name+'.json',P+'blockstates/'+name+'.json'):
    assert p in nn and json.loads(eff(p))==json.loads(n.read(p)),p;models.append(p)
   it=json.loads(eff(P+'items/'+name+'.json'))['model'];bm=json.loads(eff(P+'models/block/'+name+'.json'));assert bm['textures']=={'all':'minecraft:block/'+name};assert it['model']=='minecraft:block/'+name
   if family in TINTED:
    assert it['tints'][0]['type']=='minecraft:constant' and bm['parent']=='minecraft:block/leaves';assert all(r==g==b for r,g,b in zip(*[iter(i.tobytes())]*3));v=it['tints'][0]['value']&0xffffff;tints[family]=((v>>16)&255,(v>>8)&255,v&255)
   else:assert 'tints' not in it and len({(r,g,b) for r,g,b in zip(*[iter(i.tobytes())]*3) if r!=g or g!=b})>=4
   edge,inside=seam(i);assert inside>0 and edge<=inside*2.2,(family,edge,inside)
   visible=[(a,b) for a,b in zip(zip(*[iter(old.tobytes())]*4),zip(*[iter(i.tobytes())]*3)) if a[3]]
   lum=lambda c:0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
   prior_luma=sum(lum(a) for a,b in visible)/len(visible);new_luma=sum(lum(b) for a,b in visible)/len(visible);assert 0.80<=new_luma/prior_luma<=1.20,(family,prior_luma,new_luma)
   masks[k]=alpha;rgba=Image.open(io.BytesIO(codes[k])).convert('RGBA');rgba.putalpha(alpha);repl[k]=png(rgba);assert repl[k]!=s.read(k) and rgba.getchannel('A').tobytes()==old.getchannel('A').tobytes()
   checks.append({'name':k,'size':[64,64],'original_mode':'RGB','exact_alpha':True,'native_alpha_source_local_only':True,'tinted_neutral':family in TINTED,'simulated_item_tint':tints.get(family),'morphology':S[family][0],'prior_visible_luma':round(prior_luma,3),'new_visible_luma':round(new_luma,3),'native_mipmap_strategy':'dark_cutout','periodic_3x3_exact':True,'seam_energy':edge,'internal_edge_energy':inside,'rgba_sha256':hashlib.sha256(repl[k]).hexdigest(),'canonical_rgb_sha256':hashlib.sha256(codes[k]).hexdigest()})
  # Verify all 14 match effective inherited parent model. No native tint/state/particle metadata alterations.
  for k in (P+'models/block/leaves.json',P+'models/block/cube_all.json'):
   assert json.loads(eff(k))==json.loads(n.read(k)),k;models.append(k)
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL CANOPY v36 | original native foliage mosaics';repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(images,{k:Image.new('L',(64,64),255) for k in images},tints,preview_path)
 return {'status':'PASS_OFFLINE','version':36,'leaves':len(images),'rgb_originals':len(codes),'neutral_tinted':len(TINTED),'intrinsic_color':len(images)-len(TINTED),'exact_alpha':len(images),'native_definition_checks':len(models),'native_models_changed':0,'physical_lighting_changes':0,'total_entries':len(names),'changed_entries':len(repl),'other_entries_unchanged':len(names)-len(repl),'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft; simulated item tint and 3x3 preview only','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args();q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}));
 if a.overlay:save_canonical(a.overlay)
