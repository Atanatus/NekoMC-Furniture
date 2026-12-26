"""CEL NAVIGATOR: two original instruments, 32 directional frames each; native selector definitions unchanged."""
import argparse,copy,hashlib,io,json,math,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageColor
if not __debug__:raise RuntimeError('QA assertions required')
P='assets/minecraft/'
FAMILIES=('compass','recovery_compass')
BOUNDS={'compass':(4,8,60,56),'recovery_compass':(0,4,64,60)}
CENTERS={'compass':(32,28),'recovery_compass':(32,24)}
RADIUS=(19,12)
FRONT={'compass':('#d72f42','#ff6370'),'recovery_compass':('#19d7dc','#9dfff3')}
def digest(p,alg='sha256'):
 h=hashlib.new(alg);h.update(Path(p).read_bytes());return h.hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def poly(d,points,fill):d.polygon([(round(x),round(y)) for x,y in points],fill=fill)
def shell(kind):
 im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 if kind=='compass':
  # Original rounded octagonal travel instrument: polished silver, porcelain dial, slate shadow.
  poly(d,[(4,25),(8,17),(17,10),(28,8),(43,8),(54,14),(59,24),(59,36),(54,46),(44,53),(30,55),(17,52),(8,46),(4,37)],'#233444')
  poly(d,[(6,25),(11,17),(20,12),(30,10),(43,11),(52,17),(57,26),(57,36),(52,45),(42,51),(25,52),(15,48),(8,40)],'#78899b')
  poly(d,[(6,30),(10,39),(19,47),(30,50),(45,47),(55,39),(57,30),(55,43),(48,49),(39,53),(21,52),(12,46),(6,37)],'#536579')
  poly(d,[(9,23),(15,16),(23,13),(36,12),(48,15),(54,22),(55,30),(50,39),(42,43),(29,45),(17,42),(11,36),(8,29)],'#dce8f0')
  poly(d,[(10,24),(17,18),(26,16),(39,16),(49,20),(52,26),(51,33),(44,38),(33,40),(22,38),(14,34),(11,28)],'#233747')
  poly(d,[(14,24),(20,21),(29,19),(40,20),(47,24),(49,29),(43,34),(33,36),(22,35),(16,31)],'#637e90')
  poly(d,[(15,24),(21,21),(29,20),(39,21),(45,24),(37,27),(25,27),(18,29)],'#a5c1ca')
  d.line([(11,19),(18,15),(29,13)],fill='#ffffff',width=2)
  d.line([(19,48),(28,50),(39,49)],fill='#aebeca',width=2)
  d.line([(45,15),(51,19),(54,24)],fill='#9db0be',width=2)
 else:
  # Original dark recovery instrument: angular ceramic armor and cyan side light, distinct from travel compass.
  poly(d,[(0,22),(6,13),(17,6),(26,4),(40,4),(51,8),(59,16),(63,25),(63,38),(53,50),(42,57),(25,59),(12,54),(4,46),(0,36)],'#111e2c')
  poly(d,[(3,22),(9,14),(18,8),(29,6),(40,7),(50,11),(57,18),(60,26),(60,37),(51,48),(40,54),(26,56),(14,51),(6,43),(3,35)],'#334758')
  poly(d,[(4,34),(12,45),(25,51),(39,51),(52,44),(60,33),(59,39),(51,48),(39,54),(24,55),(13,50),(5,43)],'#1d3043')
  poly(d,[(8,20),(16,13),(25,10),(38,10),(49,14),(55,21),(57,27),(52,36),(43,42),(29,44),(17,39),(10,33),(7,26)],'#7398a5')
  poly(d,[(11,21),(19,15),(28,13),(39,14),(49,19),(53,25),(49,32),(41,37),(30,39),(19,35),(12,30)],'#101e2d')
  poly(d,[(15,22),(22,18),(30,17),(40,18),(47,22),(48,27),(42,32),(31,34),(22,32),(16,28)],'#22454e')
  d.line([(7,25),(10,18),(19,12)],fill='#8cddde',width=2)
  d.line([(45,10),(53,16),(57,24)],fill='#5a8590',width=2)
  poly(d,[(12,45),(20,49),(25,50),(25,54),(19,52),(12,49)],'#24c0d0')
  poly(d,[(31,51),(37,51),(42,49),(42,53),(36,55),(31,55)],'#58e5dc')
  poly(d,[(48,46),(54,40),(55,44),(49,49)],'#299ba9')
 # Eight understated marks, no letter N, because these instruments point to game targets rather than magnetic north.
 cx,cy=CENTERS[kind]
 for j in range(8):
  a=j*math.tau/8
  col='#e0f0f3' if kind=='compass' else '#4c777e'
  p0=(round(cx+22*math.sin(a)),round(cy-14*math.cos(a)))
  p1=(round(cx+19*math.sin(a)),round(cy-12*math.cos(a)))
  d.line([p0,p1],fill=col,width=2 if j%2==0 else 1)
 return im
def frame(kind,i):
 im=shell(kind);d=ImageDraw.Draw(im);cx,cy=CENTERS[kind]
 # Native 00 points down, 08 left, 16 up, 24 right. Elliptical projection keeps the needle on dial.
 a=i*math.tau/32;u=(-math.sin(a),math.cos(a));v=(-u[1],u[0])
 def q(t,w=0):return (cx+RADIUS[0]*(u[0]*t+v[0]*w),cy+RADIUS[1]*(u[1]*t+v[1]*w))
 front,hi=FRONT[kind];back='#c4d2db' if kind=='compass' else '#526a81'
 poly(d,[q(-.97),q(-.2,.25),q(.05,.44),q(.25,.42),q(1.09),q(.25,-.42),q(.05,-.44),q(-.2,-.25)],'#101b27')
 poly(d,[q(-.86),q(-.05,.20),q(.05,0),q(-.05,-.20)],back)
 poly(d,[q(.13,.39),q(1.03),q(.13,-.39),q(-.07,0)],front)
 poly(d,[q(.15,0),q(.96),q(.17,-.20),q(.05,-.04)],hi)
 d.ellipse((cx-3,cy-3,cx+3,cy+3),fill='#1d3040',outline='#d5e0e5' if kind=='compass' else '#88adb4')
 d.point((cx-1,cy-1),fill='#ffffff')
 return im
def renders():return {f'{P}textures/item/{t}_{i:02}.png':frame(t,i) for t in FAMILIES for i in range(32)}
def canonical():
 ims=renders();p=Path(__file__).with_name('CEL-NAVIGATOR-v38-Original.zip')
 if p.exists():
  with zipfile.ZipFile(p) as z:
   assert set(z.namelist())==set(ims)
   data={k:z.read(k) for k in ims}
   for k,i in ims.items():assert Image.open(io.BytesIO(data[k])).convert('RGBA').tobytes()==i.tobytes(),k
   return data
 return {k:png(i) for k,i in ims.items()}
def angle_delta(a,b):return abs((a-b+180)%360-180)
def angle_from_points(xs,ys,center,rad):
 assert xs
 return math.degrees(math.atan2(-(sum(xs)/len(xs)-center[0])/rad[0],(sum(ys)/len(ys)-center[1])/rad[1]))%360
def original_angle(im,kind,i,scale):
 # Exact color-coded bright front; excludes fixed cyan side lamp by searching only the dial.
 im=im.resize((scale,scale),Image.Resampling.NEAREST);cx,cy=(c*scale/64 for c in CENTERS[kind]);rx,ry=(r*scale/64 for r in RADIUS);xs=[];ys=[]
 for y in range(scale):
  for x in range(scale):
   r,g,b,a=im.getpixel((x,y));xx=x+.5;yy=y+.5
   if ((xx-cx)/rx)**2+((yy-cy)/ry)**2>1.3:continue
   if a and (r,g,b) in tuple(ImageColor.getrgb(c) for c in FRONT[kind]):
    xs.append(xx);ys.append(yy)
 return angle_delta(angle_from_points(xs,ys,(cx,cy),(rx,ry)),i*360/32),len(xs)
def native_angles(images,kind):
 # Local authorized native images used solely to measure existing angle semantics, not copied into overlay.
 all_px=[list(im.getdata()) for im in images];var={j for j in range(256) if any(q[j]!=all_px[0][j] for q in all_px[1:])}
 xx=[];yy=[];result=[]
 for i,pixels in enumerate(all_px):
  xs=[];ys=[]
  for j in var:
   r,g,b,a=pixels[j]
   yes=(r>150 and r>g*2) if kind=='compass' else (g>150 and b>150 and r<80)
   if a and yes:xs.append(j%16);ys.append(j//16)
  assert xs,(kind,i)
  center=(8,7 if kind=='compass' else 6)
  result.append(angle_delta(angle_from_points(xs,ys,center,(3,1.5)),i*360/32))
 return result
def connected_alpha(im):
 a=im.getchannel('A');points={(x,y) for y in range(64) for x in range(64) if a.getpixel((x,y))}
 if not points:return False
 seen={next(iter(points))};todo=list(seen)
 while todo:
  x,y=todo.pop()
  for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
   if p in points and p not in seen:seen.add(p);todo.append(p)
 return seen==points and set(a.tobytes())=={0,255}
def model_ids(node):
 if isinstance(node,dict):
  out={node['model']} if node.get('type')=='minecraft:model' and isinstance(node.get('model'),str) else set()
  for v in node.values():out|=model_ids(v)
  return out
 if isinstance(node,list):return set().union(*(model_ids(v) for v in node)) if node else set()
 return set()
def preview(path):
 im=Image.new('RGB',(1010,530),'#243542');d=ImageDraw.Draw(im);font=ImageFont.truetype('DejaVuSans.ttf',14);big=ImageFont.truetype('DejaVuSans.ttf',22)
 d.text((14,8),'NEKOMC / CEL NAVIGATOR v38 — directional frames',fill='white',font=big)
 for j,t in enumerate(FAMILIES):
  y=45+j*240;d.rounded_rectangle((8,y,1001,y+228),8,fill='#435161')
  d.text((18,y+6),t.replace('_',' ')+' / 32 native target-directed frames (8 shown)',fill='white',font=font)
  for k,i in enumerate(range(0,32,4)):
   a=frame(t,i);x=18+k*121;im.paste(a.resize((112,112),Image.Resampling.NEAREST),(x,y+31),a.resize((112,112),Image.Resampling.NEAREST));d.text((x+4,y+147),f'{i:02} / {i*360/32:g}°',fill='white',font=font)
   b=a.resize((16,16),Image.Resampling.NEAREST);im.paste(b,(x+8,y+178),b);b=b.resize((48,48),Image.Resampling.NEAREST);im.paste(b,(x+33,y+169),b)
 im.save(path)
def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha
 codes=canonical();checks=[];repl={};families={}
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  assert len(names)==12574 and 'CEL BARK v37' in json.loads(s.read('pack.mcmeta'))['pack']['description'],'Expected verified v37 base'
  eff=lambda k:s.read(k) if k in names else n.read(k)
  parent=P+'models/item/generated.json';assert json.loads(eff(parent))==json.loads(n.read(parent)),parent
  for t in FAMILIES:
   k=P+'items/'+t+'.json';definition=json.loads(eff(k));assert definition==json.loads(n.read(k))
   expect={'minecraft:item/'+t+f'_{i:02}' for i in range(32)};assert model_ids(definition)==expect,(t,model_ids(definition)^expect)
   native_ims=[];old_bboxes=[];old_alpha=[]
   for i in range(32):
    k=P+'models/item/'+t+f'_{i:02}.json';m=json.loads(eff(k));assert m==json.loads(n.read(k)),k
    assert m['parent']=='minecraft:item/generated' and m['textures']=={'layer0':'minecraft:item/'+t+f'_{i:02}'},k
    k=P+'textures/item/'+t+f'_{i:02}.png';assert k in names&nn and k+'.mcmeta' not in names|nn
    native_im=Image.open(io.BytesIO(n.read(k))).convert('RGBA');old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');a=Image.open(io.BytesIO(codes[k])).convert('RGBA')
    assert native_im.size==(16,16) and old.size[0]==old.size[1] and native_im.getbbox()==tuple(x//4 for x in BOUNDS[t])
    assert a.size==(64,64) and a.getbbox()==BOUNDS[t] and connected_alpha(a),k
    native_ims.append(native_im);old_bboxes.append(old.getbbox());old_alpha.append(a.getchannel('A').tobytes())
    e64,count64=original_angle(a,t,i,64);e16,count16=original_angle(a,t,i,16)
    assert e64<=11.25 and e16<=25 and count64>=45 and count16>=3,(k,e64,e16,count64,count16)
    assert a.tobytes()!=old.tobytes()
    repl[k]=codes[k];checks.append({'texture':k,'frame':i,'angle_degrees':i*360/32,'read_error_64':round(e64,3),'read_error_16':round(e16,3),'front_pixels_16':count16,'alpha_connected':True,'bbox':list(BOUNDS[t]),'sha256':hashlib.sha256(codes[k]).hexdigest()})
   prior_errors=native_angles(native_ims,t)
   assert max(prior_errors)<=15,(t,max(prior_errors))
   assert len(set(old_alpha))==1 and len({hashlib.sha256(repl[P+'textures/item/'+t+f'_{i:02}.png']).hexdigest() for i in range(32)})==32
   families[t]={'frames':32,'native_max_polar_measurement_error_degrees':round(max(prior_errors),3),'static_alpha':True,'native_dispatch_unchanged':True}
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL NAVIGATOR v38 | original compass instruments';repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(preview_path)
 return {'status':'PASS_OFFLINE','version':38,'navigation_frames':64,'families':families,'unchanged_native_definitions':67,'total_entries':len(names),'changed_entries':len(repl),'other_entries_unchanged':len(names)-len(repl),'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending Minecraft','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2));print({k:v for k,v in q.items() if k!='checks'})
 if a.overlay:
  data=canonical()
  with zipfile.ZipFile(a.overlay,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in data.items():z.writestr(k,v)
