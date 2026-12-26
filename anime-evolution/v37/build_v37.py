"""CEL BARK: ten original illustrated bark and end-grain pairs. No native pixels in public overlay."""
import argparse,copy,hashlib,io,json,math,random,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat,ImageChops
if not __debug__: raise RuntimeError("QA assertions required")
P='assets/minecraft/'
# Individually directed silhouettes, tonal steps, groove frequency and growth rings.
# (bark shadow, ground, broad lit plate, accent; heartwood ring shadow, wood, cut highlight)
SPEC={
'acacia':('plates',7,('#48413b','#655e54','#83796b','#a09482'),('#6b3219','#a25b32','#c9864e'),6),
'birch':('scars',8,('#63676a','#e0dfd6','#f4f3e8','#b6bac0'),('#99814f','#c4b37b','#e2d4a0'),6),
'cherry':('scars',6,('#251a25','#3d2937','#53394a','#795566'),('#a87970','#c99390','#e8b6ae'),5),
'dark_oak':('plates',6,('#271d0f','#3b2b18','#523c22','#725430'),('#271508','#38210e','#56351c'),7),
'jungle':('vines',6,('#352c15','#51421b','#705a2b','#987b43'),('#8a5a32','#a87043','#ca9b64'),5),
'mangrove':('plates',8,('#3d3123','#5a4631','#795b42','#9b7a56'),('#401b17','#57251d','#853f35'),6),
'oak':('plates',5,('#4b3822','#705633','#8d7046','#b18d5a'),('#8a6633','#a98249','#d1ab71'),6),
'pale_oak':('scars',7,('#493d40','#625657','#827574','#a89793'),('#a19492','#d1c7c4','#f2e8e1'),5),
'poplar':('fibers',9,('#3b2d21','#57442f','#72583d','#967655'),('#6e5e51','#88766a','#b3a092'),7),
'spruce':('scales',7,('#25190e','#342213','#51351d','#73502d'),('#62401e','#82582e','#b0884d'),8)}
def digest(p,alg='sha256'):
 h=hashlib.new(alg);h.update(Path(p).read_bytes());return h.hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def side(spec):
 kind,count,(shadow,base,lit,accent),_,_=SPEC[spec];rng=random.Random('NEKOMC-37:'+spec)
 im=Image.new('RGBA',(192,192),base);d=ImageDraw.Draw(im)
 def poly(ps,c):
  for i in range(-1,4):
   for j in range(-1,4):d.polygon([(round(x+64*i),round(y+64*j)) for x,y in ps],fill=c)
 def line(ps,c,w=1):
  for i in range(-1,4):
   for j in range(-1,4):d.line([(round(x+64*i),round(y+64*j)) for x,y in ps],fill=c,width=w)
 if kind=='scars':
  # Birch's horizontal lenticels, cherry's subtler crimson slits; no generic vertical dark-grain substitution.
  for i in range(13):
   x=rng.uniform(0,64);y=rng.uniform(0,64);w=rng.uniform(6,15 if spec=='birch' else 12);h=rng.uniform(1,3)
   poly([(x-w/2,y),(x-w*.2,y-h),(x+w*.28,y-h*.55),(x+w/2,y),(x+w*.15,y+h),(x-w*.32,y+h*.45)],shadow if i%3 else accent)
   line([(x-w*.28,y+h+1),(x+w*.22,y+h+1)],lit,1)
  for i in range(count):
   x=rng.uniform(0,64);y=rng.uniform(0,64);w=rng.uniform(3,8);h=rng.uniform(6,18)
   poly([(x,y),(x+w*.5,y+2),(x+w,y+h*.35),(x+w*.58,y+h),(x+w*.12,y+h*.75)],lit if i%2 else base)
 else:
  # Periodic kinked ribbons, each species uses a different cadence and section shape.
  for i in range(count):
   x=(i+.5)*64/count+rng.uniform(-1.5,1.5);phase=rng.uniform(0,math.tau);a=rng.uniform(1.0,2.7);w=64/count*rng.uniform(.28,.50)
   ys=list(range(0,65,8));xs=[x+a*math.sin(phase+2*math.pi*y/64)+.7*math.sin(phase*2+4*math.pi*y/64) for y in ys]
   poly([(xx-w*.52,y) for xx,y in zip(xs,ys)]+[(xx+w*.52,y) for xx,y in reversed(list(zip(xs,ys)))],lit)
   line([(xx-w*.60,y) for xx,y in zip(xs,ys)],shadow,2 if spec in ('oak','dark_oak','mangrove') else 1)
   for y0 in (rng.uniform(1,19),rng.uniform(24,44),rng.uniform(47,64)):
    cx=x+a*math.sin(phase+math.tau*y0/64);ln=rng.uniform(5,14)
    poly([(cx-w*.25,y0),(cx+w*.52,y0+2),(cx+w*.30,y0+ln),(cx-w*.35,y0+ln*.70)],accent if i%3==0 else lit)
    if kind=='scales':line([(cx-w*.55,y0),(cx+.3,y0+3),(cx+w*.55,y0+1)],shadow,1)
    if kind=='plates':line([(cx-w*.47,y0),(cx+.3,y0+2)],base,1)
    if kind=='fibers':line([(cx-.4,y0),(cx+.3,y0+ln)],shadow,1)
  if kind=='vines':
   for i in range(5):
    x=rng.uniform(0,64);y=rng.uniform(0,64);h=rng.uniform(7,15);poly([(x,y),(x+3,y+3),(x+2,y+h),(x-1,y+h*.7)],'#655d33')
 tile=im.crop((64,64,128,128));l=tile.convert('L').load()
 # Choose periodic phase where tile boundaries cross few plate edges.
 bx=min(range(64),key=lambda x:sum(abs(l[x,y]-l[(x-1)%64,y]) for y in range(64)))
 by=min(range(64),key=lambda y:sum(abs(l[x,y]-l[x,(y-1)%64]) for x in range(64)))
 return ImageChops.offset(tile,-bx,-by)
def end(spec):
 kind,count,(shadow,base,lit,accent),(ring,wood,hi),rings=SPEC[spec];rng=random.Random('NEKOMC-37:end:'+spec)
 im=Image.new('RGBA',(64,64),base);d=ImageDraw.Draw(im)
 # Bark border, then an irregular squared-round cambium edge and expanded concentric growth layers.
 cx=31+rng.uniform(-1.5,1.5);cy=31+rng.uniform(-1.5,1.5);p=rng.uniform(0,math.tau);n=64
 def outline(r):
  pts=[]
  for i in range(n):
   a=math.tau*i/n;ux,uy=math.cos(a),math.sin(a);norm=max(abs(ux),abs(uy))**.45
   rr=r*(1+.035*math.sin(3*a+p)+.025*math.cos(5*a+p*.6))
   pts.append((round(cx+ux*rr/norm),round(cy+uy*rr/norm)))
  return pts
 d.polygon(outline(29),fill=shadow);d.polygon(outline(27.5),fill=hi);d.polygon(outline(25.8),fill=wood)
 for j in range(rings,0,-1):
  r=24*j/rings
  d.polygon(outline(r),fill=ring)
  d.polygon(outline(max(.8,r-1.0)),fill=wood)
  if j%2==0:
   pts=outline(r-1.8);start=int((j*7+p*9)%n);seq=[pts[(start+i)%n] for i in range(15)];d.line(seq,fill=hi,width=1)
 d.ellipse((round(cx)-1,round(cy)-1,round(cx)+1,round(cy)+1),fill=ring)
 # Bark edge facets drawn separately; no fake radial lighting baked into whole face.
 for i in range(12):
  a=i*math.tau/12+p;u=max(abs(math.cos(a)),abs(math.sin(a)));x=cx+math.cos(a)*31/u;y=cy+math.sin(a)*31/u
  d.line([(round(x),round(y)),(round(cx+(x-cx)*.91),round(cy+(y-cy)*.91))],fill=lit,width=2)
 return im
def renders():return {P+'textures/block/'+s+'_log'+x+'.png':f(s) for s in SPEC for x,f in (('',side),('_top',end))}
def canonical():
 p=Path(__file__).with_name('CEL-BARK-v37-Original.zip');ims=renders()
 if p.exists():
  with zipfile.ZipFile(p) as z:
   assert set(z.namelist())==set(ims)
   result={k:z.read(k) for k in ims}
   for k,i in ims.items():assert Image.open(io.BytesIO(result[k])).convert('RGBA').tobytes()==i.tobytes(),k
   return result
 return {k:png(i) for k,i in ims.items()}
def preview(path):
 ims=renders();p=Image.new('RGB',(1020,1240),'#293542');d=ImageDraw.Draw(p);font=ImageFont.truetype('DejaVuSans.ttf',14);big=ImageFont.truetype('DejaVuSans.ttf',23)
 d.text((16,8),'NEKOMC / CEL BARK 37 — original bark + cut grain',fill='white',font=big)
 for j,s in enumerate(SPEC):
  x=10+(j%2)*505;y=44+(j//2)*238;d.rounded_rectangle((x,y,x+493,y+225),7,fill='#435161');d.text((x+10,y+5),s.replace('_',' ')+' / '+SPEC[s][0],font=font,fill='white')
  a=ims[P+'textures/block/'+s+'_log.png'];b=ims[P+'textures/block/'+s+'_log_top.png']
  for ix in range(3):
   for iy in range(3):p.paste(a,(x+8+ix*64,y+28+iy*64))
  p.paste(b.resize((128,128)),(x+214,y+30));p.paste(a.resize((64,64)),(x+360,y+32));p.paste(b,(x+360,y+108));d.text((x+214,y+171),'end grain | 2x',font=font,fill='white')
 p.save(path)
def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha
 codes=canonical();checks=[];repl={};models=set()
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  eff=lambda k:s.read(k) if k in names else n.read(k)
  for sp in SPEC:
   for name in (sp+'_log',sp+'_wood'):
    for path in ('models/block/'+name+'.json','items/'+name+'.json','blockstates/'+name+'.json'):
     k=P+path;assert json.loads(eff(k))==json.loads(n.read(k)),k;models.add(k)
    st=json.loads(eff(P+'blockstates/'+name+'.json'));assert set(st['variants'])=={'axis=x','axis=y','axis=z'}
   for kind in ('log','wood'):
    st=json.loads(eff(P+'blockstates/'+sp+'_'+kind+'.json'))
    for variant in st['variants'].values():
     k=P+'models/'+variant['model'].removeprefix('minecraft:')+'.json'
     m=json.loads(eff(k));assert m==json.loads(n.read(k));models.add(k)
     expect=sp+'_log_top' if kind=='log' else sp+'_log'
     assert m['textures']=={'end':'minecraft:block/'+expect,'side':'minecraft:block/'+sp+'_log'},k
     parent=m['parent'].removeprefix('minecraft:');pk=P+'models/'+parent+'.json'
     assert json.loads(eff(pk))==json.loads(n.read(pk));models.add(pk)
  for k,data in codes.items():
   assert k in names&nn and k+'.mcmeta' not in names|nn,k
   im=Image.open(io.BytesIO(data)).convert('RGBA');old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');orig=Image.open(io.BytesIO(n.read(k))).convert('RGBA')
   assert im.size==old.size==(64,64) and orig.size==(16,16) and all(x.getchannel('A').getextrema()==(255,255) for x in (im,old,orig)),k
   prior,new=[ImageStat.Stat(x.convert('L')).mean[0] for x in (old,im)]
   assert .76<=new/prior<=1.26,(k,prior,new)
   assert im.tobytes()!=old.tobytes() and len(set(im.getcolors(4096) or []))>=3
   seam=None
   if not k.endswith('_top.png'):
    px=im.convert('L').load();cross=sum(abs(px[0,i]-px[63,i])+abs(px[i,0]-px[i,63]) for i in range(64))/128;inside=sum(abs(px[x,y]-px[x+1,y])+abs(px[y,x]-px[y,x+1]) for x in range(63) for y in range(64))/(2*63*64)
    assert cross<=max(1.5,inside*2.7),(k,cross,inside);seam=[round(cross,3),round(inside,3)]
   repl[k]=data;checks.append({'texture':k,'opaque':True,'previous_luma':round(prior,3),'new_luma':round(new,3),'seam_energy_vs_internal':seam,'sha256':hashlib.sha256(data).hexdigest()})
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL BARK v37 | original tree bark and cut grain';repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for i in s.infolist():z.writestr(copy.copy(i),repl[i.filename] if i.filename in repl else s.read(i.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(preview_path)
 return {'status':'PASS_OFFLINE','version':37,'bark_textures':len(codes),'species':len(SPEC),'opaque_exact':len(codes),'native_definition_checks':len(models),'total_entries':len(names),'changed_entries':len(repl),'other_entries_unchanged':len(names)-len(repl),'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending Minecraft','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--expected-sha');p.add_argument('--overlay',type=Path)
 a=p.parse_args();q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2));print({k:v for k,v in q.items() if k!='checks'})
 if a.overlay:
  data=canonical()
  with zipfile.ZipFile(a.overlay,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in data.items():z.writestr(k,v)
