"""CEL TRANSIT: original metallic rail artwork with native shape/UV and powered state preservation."""
import argparse,copy,hashlib,io,json,math,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
if not __debug__:raise RuntimeError('QA assertions required')
P='assets/minecraft/'
FAMILIES=('rail','rail_corner','powered_rail','powered_rail_on','detector_rail','detector_rail_on','activator_rail','activator_rail_on')
BASE=('rail','powered_rail','detector_rail','activator_rail')
METAL=((37,49,60),(83,107,120),(186,216,226),(241,246,239))
GOLD=((79,52,48),(156,104,57),(234,185,97),(255,241,172))
WOOD=((52,42,45),(93,72,61),(137,108,81),(166,135,100))
CONCRETE=((44,56,66),(85,104,111),(138,154,153),(171,184,177))
ACC={'powered_rail':((83,41,57),(138,65,57)), 'powered_rail_on':((207,69,39),(255,205,83)),
 'detector_rail':((45,64,78),(82,116,132)), 'detector_rail_on':((15,134,157),(142,243,235)),
 'activator_rail':((66,44,74),(122,76,108)), 'activator_rail_on':((180,48,105),(255,146,209))}
def digest(p,alg='sha256'):return hashlib.new(alg,Path(p).read_bytes()).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def rail_color(off,pal):
 t=abs(off)
 return pal[0] if t>3 else pal[1] if t>1.8 else pal[2] if t>.7 else pal[3]
def render(name):
 # Fully original opaque RGB material design. Native alpha is used only locally after this drawing.
 im=Image.new('RGB',(64,64));pix=im.load()
 for y in range(64):
  for x in range(64):
   xx=x+.5;yy=y+.5
   curve=name=='rail_corner';powered=name.startswith('powered')
   pal=GOLD if powered else METAL
   if curve:
    radius=math.hypot(64-xx,64-yy);off=radius-(52 if radius>=32 else 12)
    tangent=math.atan2(64-yy,64-xx)
    along=round(tangent*32)%16
   else:
    off=xx-(12 if xx<32 else 52);along=y%16
   tie=WOOD if name in ('rail','rail_corner') else CONCRETE
   # Sculpted tie, dark bevel, broad warm face and clipped fine highlights.
   c=tie[0] if along in (0,1,2,12,13,14,15) else tie[3] if along==4 else tie[2] if along<=9 else tie[1]
   if 20<=abs(xx-32)<=24 and along in (5,6):c=tie[0]
   if name.startswith('detector') and 20<=x<44 and 20<=y<44:
    # Central sensor plate, color separated from activator and propulsion rails.
    lo,hi=ACC[name];edge=min(x-20,43-x,y-20,43-y)
    c=lo if edge<3 else hi if edge<5 or 28<=x<36 and 28<=y<36 else (76,89,101)
   elif name.startswith('powered') or name.startswith('activator'):
    lo,hi=ACC[name]
    if 20<=x<44:
     # State indicator lies on electrically active cross-ties and the continuous center contacts.
     if 28<=x<36 and (along<4 or along>=12):c=hi if 30<=x<34 else lo
     elif 5<=along<=10 and (20<=x<27 or 37<=x<44):c=hi if along in (6,7) else lo
   if abs(off)<4.0:c=rail_color(off,pal)
   # Rail shoulders stay metallic at the curved stair-step fringe, not at sleeper centers.
   elif curve and abs(off)<5.5 and along not in (4,5,6,7,8,9,10):c=pal[0]
   if powered and 16<=abs(xx-32)<20:c=GOLD[0] if along in (0,15) else GOLD[1]
   pix[x,y]=c
 # Match border rail heads exactly between straight and curve without changing the native alpha.
 if name=='rail_corner':
  for x in list(range(8,16))+list(range(48,56)):
   c=rail_color(x+.5-(12 if x<32 else 52),METAL)
   pix[x,63]=c;pix[63,x]=c
 return im
def renders():return {P+'textures/block/'+name+'.png':render(name) for name in FAMILIES}
def canonical():
 ims=renders();p=Path(__file__).with_name('CEL-TRANSIT-v40-Original-RGB.zip')
 if not p.exists():return {k:png(i) for k,i in ims.items()}
 with zipfile.ZipFile(p) as z:
  assert set(z.namelist())==set(ims)
  data={k:z.read(k) for k in ims}
 for k,im in ims.items():
  q=Image.open(io.BytesIO(data[k]));assert q.mode=='RGB' and q.size==(64,64) and q.tobytes()==im.tobytes(),k
 return data
def signatures(images):
 # Fixed steel/bronze heads across every active state. Distinct central color signals.
 for i in ('powered_rail','detector_rail','activator_rail'):
  a=images[i];b=images[i+'_on']
  assert all(a.getpixel((x,y))==b.getpixel((x,y)) for x in list(range(8,16))+list(range(48,56)) for y in range(64))
  assert len([1 for y in range(64) for x in range(20,44) if a.getpixel((x,y))!=b.getpixel((x,y))])>=120
  al=a.resize((16,16),Image.Resampling.NEAREST);bl=b.resize((16,16),Image.Resampling.NEAREST)
  assert len([1 for y in range(16) for x in range(5,11) if al.getpixel((x,y))!=bl.getpixel((x,y))])>=6
  assert sum(sum(b.getpixel((x,y))) for x in range(20,44) for y in range(64))>sum(sum(a.getpixel((x,y))) for x in range(20,44) for y in range(64))
 a=images['rail'];b=images['rail_corner']
 for x in list(range(8,16))+list(range(48,56)):
  assert a.getpixel((x,0))==a.getpixel((x,63))==b.getpixel((x,63))==b.getpixel((63,x)),x
 assert len({i.tobytes() for i in images.values()})==8
def illustration(name):
 # Independent analytic schematic mask: round-ended sleepers and narrower continuous rails.
 # Not the local native mask; public visual explains the design, not exact in-game cutout.
 a=render(name);mask=Image.new('L',(64,64));d=ImageDraw.Draw(mask)
 if name=='rail_corner':
  for t in (0.25,.80,1.30):
   x0,y0=64-8*math.cos(t),64-8*math.sin(t)
   x1,y1=64-58*math.cos(t),64-58*math.sin(t)
   d.line([(x0,y0),(x1,y1)],fill=255,width=6)
  for rr in (12,52):
   d.arc((64-rr,64-rr,64+rr,64+rr),180,270,fill=255,width=6)
 else:
  for t in (8,24,40,56):d.rounded_rectangle((5,t-3,58,t+3),radius=2,fill=255)
  for c in (12,52):d.rectangle((c-3,0,c+2,63),fill=255)
  if name.startswith('powered'):
   for c in (17,47):d.rectangle((c-1,0,c+1,63),fill=255)
  if name.startswith('detector'):d.rounded_rectangle((20,20,43,43),radius=3,fill=255)
  if name.startswith(('powered','activator')):d.rectangle((29,6,34,57),fill=255)
 a.putalpha(mask);return a
def public_preview(path):
 p=Image.new('RGB',(1000,490),'#293542');d=ImageDraw.Draw(p);f=ImageFont.truetype('DejaVuSans.ttf',14);b=ImageFont.truetype('DejaVuSans.ttf',23)
 d.text((16,8),'NEKOMC / CEL TRANSIT v40 — original material designs',fill='white',font=b)
 d.text((16,36),'Analytic illustration masks, not native game silhouettes',fill='#bed3e0',font=f)
 for j,name in enumerate(FAMILIES):
  x=15+(j%4)*245;y=65+(j//4)*204;d.rounded_rectangle((x,y,x+233,y+194),8,fill='#425161')
  d.text((x+8,y+7),name.replace('_',' '),fill='white',font=f)
  a=illustration(name).resize((160,160),Image.Resampling.NEAREST);p.paste(a,(x+7,y+28),a)
  small=illustration(name).resize((16,16),Image.Resampling.NEAREST);p.paste(small,(x+195,y+35),small)
  p.paste(small.resize((56,56),Image.Resampling.NEAREST),(x+174,y+62),small.resize((56,56),Image.Resampling.NEAREST))
 p.save(path)
def private_preview(images,path):
 p=Image.new('RGB',(1060,620),'#283a49');d=ImageDraw.Draw(p);f=ImageFont.truetype('DejaVuSans.ttf',14);big=ImageFont.truetype('DejaVuSans.ttf',22)
 d.text((15,12),'NEKOMC / CEL TRANSIT v40 — local composite, not in-game',fill='white',font=big)
 for j,name in enumerate(FAMILIES):
  x=15+(j%4)*260;y=50+(j//4)*185;d.rounded_rectangle((x,y,x+250,y+176),8,fill='#52606a');d.text((x+8,y+7),name.replace('_',' '),fill='white',font=f)
  a=images[name].resize((128,128),Image.Resampling.NEAREST);p.paste(a,(x+12,y+30),a)
  b=images[name].resize((16,16),Image.Resampling.NEAREST);p.paste(b,(x+150,y+40),b);b=b.resize((64,64),Image.Resampling.NEAREST);p.paste(b,(x+151,y+66),b)
 # 90-degree transition, two straight segments on each side.
 d.text((17,430),'Straight / curve joins and repeating sleepers',fill='white',font=f)
 straight=images['rail'].resize((72,72),Image.Resampling.NEAREST)
 curve=images['rail_corner'].resize((72,72),Image.Resampling.NEAREST)
 p.paste(curve,(35,465),curve);p.paste(straight,(35,537),straight)
 side=straight.transpose(Image.Transpose.ROTATE_90)
 for i in range(3):p.paste(side,(107+i*72,465),side)
 for j,name in enumerate(('powered_rail','powered_rail_on','detector_rail','detector_rail_on','activator_rail','activator_rail_on')):
  a=images[name].resize((72,72),Image.Resampling.NEAREST)
  p.paste(a,(350+j*110,500),a)
 p.save(path)
def check_masks(images,orig):
 # Exact local alpha and changed active signals on existing visible pixels.
 for n,im in images.items():
  assert im.getchannel('A').tobytes()==orig[n].tobytes(),n
  assert set(orig[n].tobytes())=={0,255}
 for n in ('powered_rail','detector_rail','activator_rail'):
  a,b=images[n],images[n+'_on']
  assert orig[n].tobytes()==orig[n+'_on'].tobytes()
  for scale in (64,16):
   A=a.resize((scale,scale),Image.Resampling.NEAREST);B=b.resize((scale,scale),Image.Resampling.NEAREST)
   count=sum(x!=y and x[3]>0 for x,y in zip(A.getdata(),B.getdata()))
   assert count>=(80 if scale==64 else 5),(n,scale,count)
 return True
def apply(source,native,out,expected_sha=None,preview_path=None,private_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source.resolve()!=out.resolve()
 if expected_sha:assert digest(source)==expected_sha
 codes=canonical();original={n:Image.open(io.BytesIO(codes[P+'textures/block/'+n+'.png'])) for n in FAMILIES}
 signatures(original);images={};masks={};repl={};checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist())==12574 and s.testzip() is None
  assert 'CEL HOROLOGE v39' in json.loads(s.read('pack.mcmeta'))['pack']['description']
  eff=lambda k:s.read(k) if k in names else n.read(k)
  defs=sorted(k for k in nn if k.startswith(P) and k.endswith('.json') and 'rail' in k and any('/'+part+'/' in k for part in ('models','blockstates','items')))
  assert len(defs)==38
  for k in defs:assert json.loads(eff(k))==json.loads(n.read(k)),k
  # Exact native item model and blockstate topology, including four rotations and six slopes.
  for family in BASE:
   b=json.loads(eff(P+'blockstates/'+family+'.json'))['variants']
   assert len(b)==(10 if family=='rail' else 12),(family,len(b))
   assert json.loads(eff(P+'models/item/'+family+'.json'))['textures']=={'layer0':'minecraft:block/'+family}
  for name,im in original.items():
   k=P+'textures/block/'+name+'.png';assert k in names&nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');orig=Image.open(io.BytesIO(n.read(k))).convert('RGBA')
   assert orig.size==(16,16) and old.size==im.size==(64,64) and im.mode=='RGB'
   alpha=orig.getchannel('A').resize(im.size,Image.Resampling.NEAREST);assert alpha.tobytes()==old.getchannel('A').tobytes()
   a=im.copy();a.putalpha(alpha);assert a.tobytes()!=old.tobytes();images[name]=a;masks[name]=alpha;repl[k]=png(a)
   checks.append({'name':name,'native_alpha_exact':True,'public_rgb_sha256':hashlib.sha256(codes[k]).hexdigest(),'private_rgba_sha256':hashlib.sha256(repl[k]).hexdigest()})
  check_masks(images,masks)
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL TRANSIT v40 | original native railway materials'
  repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:public_preview(preview_path)
 if private_path:private_preview(images,private_path)
 return {'status':'PASS_OFFLINE','version':40,'rail_textures':8,'original_rgb':8,'exact_alpha':8,'native_definitions':len(defs),'native_model_changes':0,'total_entries':len(names),'changed_entries':len(repl),'other_entries_unchanged':len(names)-len(repl),'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending Minecraft','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--private-preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview,a.private_preview);a.qa.write_text(json.dumps(q,indent=2));print(q)
 if a.overlay:
  data=canonical()
  with zipfile.ZipFile(a.overlay,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in data.items():z.writestr(k,v)
