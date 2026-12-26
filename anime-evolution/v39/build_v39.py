"""CEL HOROLOGE: original sky-window clock; native world-clock dispatch and random fallback unchanged."""
import argparse,copy,hashlib,io,json,math,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
if not __debug__:raise RuntimeError('QA assertions required')
P='assets/minecraft/'
PREFIX=P+'textures/item/clock_'
N=64
SUN=(255,218,122,255);MOON=(186,219,245,255)
DAY=(89,166,206,255);NIGHT=(25,37,77,255)
def digest(p,alg='sha256'):return hashlib.new(alg,Path(p).read_bytes()).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def poly(d,pts,fill):d.polygon(pts,fill=fill)
def frame(i):
 im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 # Original inset hexagonal bronze watch, tapered lower housing; fixed silhouette.
 poly(d,[(4,19),(11,7),(23,1),(29,0),(35,0),(45,5),(54,13),(59,24),(59,41),(53,53),(41,61),(35,63),(28,63),(17,59),(8,50),(4,39)],'#342737')
 poly(d,[(6,20),(13,9),(24,3),(37,3),(47,8),(55,18),(57,26),(57,40),(51,51),(40,59),(27,60),(16,55),(9,47),(6,37)],'#a8784c')
 poly(d,[(6,28),(10,40),(19,49),(31,53),(43,49),(54,39),(57,28),(57,41),(50,52),(40,59),(27,60),(16,55),(9,47),(6,37)],'#76503f')
 poly(d,[(8,20),(15,11),(25,5),(37,5),(47,10),(53,18),(54,25),(47,32),(17,32),(10,27)],'#f5cf8c')
 d.line([(13,14),(24,7),(33,7)],fill='#fff0c1',width=2)
 d.line([(44,11),(51,17),(54,24)],fill='#d3a66c',width=2)
 # Lens window. The upper half is a view into an abstract rotating sky: noon/celestial disc centered at top,
 # sunset right, midnight moon centered, sunrise left. No independent animation or real-world time.
 d.ellipse((9,9,54,49),fill='#322c3b')
 mask=Image.new('L',(64,64));md=ImageDraw.Draw(mask)
 md.ellipse((12,12,51,49),fill=255);md.rectangle((0,35,63,63),fill=0)
 sky=Image.new('RGBA',(64,64));s=ImageDraw.Draw(sky)
 a=i*math.tau/N
 for y in range(12,35):
  for x in range(12,52):
   # Half of a revolving celestial wheel, line transitions through horizon at quarters.
   light=math.cos(a)*(33-y)+math.sin(a)*(x-31.5)
   c=DAY if light>=0 else NIGHT
   if light>=0 and light<4:c=(231,151,108,255)
   elif light<0 and light>=-4:c=(103,83,133,255)
   sky.putpixel((x,y),c)
 for x,y in [(19,17),(43,18),(37,24),(24,27)]:
  if sky.getpixel((x,y))==NIGHT:s.point((x,y),fill='#9aa9d0')
 for phase,col,radius in [(a,SUN,6),(a+math.pi,MOON,6)]:
  x=round(31.5+17*math.sin(phase));y=round(34-18*math.cos(phase))
  s.ellipse((x-radius,y-radius,x+radius,y+radius),fill='#925640' if col==SUN else '#667fba')
  s.ellipse((x-radius+1,y-radius+1,x+radius-1,y+radius-1),fill=col)
  if col==MOON:s.ellipse((x+2,y-4,x+5,y-1),fill='#708dc7')
  else:s.line([(x-3,y-3),(x,y-4),(x+2,y-3)],fill='#fff5bd',width=1)
 im.paste(sky,(0,0),mask)
 d=ImageDraw.Draw(im)
 # Fixed low-profile bezel, enamel plaque and cardinal time marks.
 d.line([(12,35),(51,35)],fill='#322c3b',width=2)
 poly(d,[(12,37),(51,37),(48,46),(40,52),(24,53),(16,47)],'#b58450')
 poly(d,[(16,39),(47,39),(43,46),(36,49),(28,49),(20,45)],'#473d48')
 poly(d,[(20,40),(43,40),(40,44),(33,47),(26,45)],'#d39f69')
 d.line([(23,41),(35,41)],fill='#fbe0a4',width=2)
 d.line([(21,54),(30,57),(40,54)],fill='#d6a86e',width=2)
 # Minute index in the center of the stationary window, above rather than obscuring the disc.
 poly(d,[(29,7),(34,7),(32,12)],'#785343')
 return im
def canonical():
 ims={PREFIX+f'{i:02}.png':frame(i) for i in range(N)}
 p=Path(__file__).with_name('CEL-HOROLOGE-v39-Original.zip')
 if not p.exists():return {k:png(im) for k,im in ims.items()}
 with zipfile.ZipFile(p) as z:
  assert set(z.namelist())==set(ims)
  data={k:z.read(k) for k in ims}
 for k,im in ims.items():assert Image.open(io.BytesIO(data[k])).convert('RGBA').tobytes()==im.tobytes(),k
 return data
def centroid(im,col,scale):
 im=im.resize((scale,scale),Image.Resampling.NEAREST);pts=[(x+.5,y+.5) for y in range(scale) for x in range(scale) if im.getpixel((x,y))==col]
 if not pts:return None
 return tuple(sum(p[j] for p in pts)/len(pts)*64/scale for j in (0,1))+(len(pts),)
def phase_check(images):
 assert len(images)==64 and len({im.tobytes() for im in images})==64
 checks=[]
 for i,im in enumerate(images):
  for scale in (64,16):
   for j,col in enumerate((SUN,MOON)):
    a=i*math.tau/64+j*math.pi;x=31.5+17*math.sin(a);above=math.cos(a)
    c=centroid(im,col,scale)
    if above>.40:
     assert c and c[2]>=(3 if scale==16 else 18),(i,scale,j,c)
     assert abs(c[0]-x)<=4.1,(i,scale,j,c,x)
    if above<-.5:assert not c,(i,scale,j,c)
    checks.append((i,scale,j,c))
 # Explicit cardinal day-night semantics and sunrise/sunset asymmetry.
 for i,col in ((0,SUN),(32,MOON)):
  c=centroid(images[i],col,16);assert c and abs(c[0]-32)<4 and c[1]<22
 for i in (8,24,40,56):
  col=SUN if i in (8,56) else MOON
  c=centroid(images[i],col,16);assert c and (c[0]>37 if i in (8,40) else c[0]<27),(i,c)
 return checks
def native_phase(ims):
 # Native measurements only, no source RGB/alpha output: 00 sun centered above horizon,
 # 08/56 sun right/left, 32 moon centered. Native moon decor is gray-blue.
 for i in (0,8,56):
  px=[(x,y) for y in range(9) for x in range(16) if ims[i].getpixel((x,y))[:3]==(255,255,0)]
  assert px
  avg=sum(x for x,y in px)/len(px)
  assert (6<avg<9 if i==0 else avg>9 if i==8 else avg<6),(i,avg)
 for i in (24,32,40):
  px=[(x,y) for y in range(9) for x in range(16) if (lambda p:60<p[0]<180 and p[0]==p[1] and p[2]>p[0]+15)(ims[i].getpixel((x,y)))]
  assert px
  avg=sum(x for x,y in px)/len(px)
  assert (6<avg<9 if i==32 else avg<6 if i==24 else avg>9),(i,avg)
def preview(path):
 im=Image.new('RGB',(1010,420),'#283a49');d=ImageDraw.Draw(im);f=ImageFont.truetype('DejaVuSans.ttf',14);b=ImageFont.truetype('DejaVuSans.ttf',23)
 d.text((16,12),'NEKOMC / CEL HOROLOGE v39',fill='white',font=b)
 labels=['Mediodia','Tarde','Ocaso','Anochecer','Medianoche','Madrugada','Alba','Manana']
 for k,i in enumerate(range(0,64,8)):
  x=18+k*124;a=frame(i);large=a.resize((112,112),Image.Resampling.NEAREST)
  im.paste(large,(x,73),large);d.text((x,191),labels[k],fill='white',font=f)
  small=a.resize((16,16),Image.Resampling.NEAREST);im.paste(small,(x,229),small);large=small.resize((64,64),Image.Resampling.NEAREST);im.paste(large,(x+30,212),large)
 d.text((16,303),'64 native time states / fixed bronze housing / original day and night artwork',fill='white',font=f)
 d.text((16,330),'16px sample shown beside magnification. Native world-clock selector unchanged.',fill='white',font=f)
 im.save(path)
def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source.resolve()!=out.resolve()
 if expected_sha:assert digest(source)==expected_sha
 codes=canonical();images=[Image.open(io.BytesIO(codes[PREFIX+f'{i:02}.png'])).convert('RGBA') for i in range(64)]
 phase_check(images)
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist())
  assert len(names)==len(s.namelist())==12574 and s.testzip() is None
  assert 'CEL NAVIGATOR v38' in json.loads(s.read('pack.mcmeta'))['pack']['description']
  eff=lambda k:s.read(k) if k in names else n.read(k)
  k=P+'items/clock.json';j=json.loads(eff(k));assert j==json.loads(n.read(k))
  selector=j['model'];assert selector['type']=='minecraft:select' and selector['property']=='minecraft:context_dimension'
  assert len(selector['cases'])==1 and selector['cases'][0]['when']=='minecraft:overworld'
  for node,src in ((selector['cases'][0]['model'],'daytime'),(selector['fallback'],'random')):
   assert node['type']=='minecraft:range_dispatch' and node['property']=='minecraft:time' and node['source']==src and node['scale']==64.0
   entries=node['entries'];assert len(entries)==65
   for i,e in enumerate(entries):
    assert e['threshold']==(0 if i==0 else i-.5) and e['model']=={'type':'minecraft:model','model':f'minecraft:item/clock_{i%64:02}'},(i,e)
  k=P+'models/item/generated.json';assert json.loads(eff(k))==json.loads(n.read(k))
  native_ims=[]
  for i,im in enumerate(images):
   k=P+'models/item/'+f'clock_{i:02}.json';m=json.loads(eff(k));assert m==json.loads(n.read(k)) and m['parent']=='minecraft:item/generated' and m['textures']=={'layer0':f'minecraft:item/clock_{i:02}'}
   k=PREFIX+f'{i:02}.png';assert k in names&nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');ni=Image.open(io.BytesIO(n.read(k))).convert('RGBA')
   assert ni.size==(16,16) and ni.getbbox()==(1,0,15,16)
   assert im.size==(64,64) and im.getbbox()==(4,0,60,64) and set(im.getchannel('A').tobytes())=={0,255}
   assert im.getchannel('A').tobytes()==images[0].getchannel('A').tobytes() and im.tobytes()!=old.tobytes()
   native_ims.append(ni)
  native_phase(native_ims)
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL HOROLOGE v39 | original celestial clock'
  repl=dict(codes);repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(preview_path)
 return {'status':'PASS_OFFLINE','version':39,'clock_frames':64,'native_dispatch_unchanged':True,'native_definitions':66,'total_entries':len(names),'changed_entries':len(repl),'other_entries_unchanged':len(names)-len(repl),'canonical_pngs':64,'phase_checks_64_and_16':256,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending Minecraft'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2));print(q)
 if a.overlay:
  data=canonical()
  with zipfile.ZipFile(a.overlay,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in data.items():z.writestr(k,v)
