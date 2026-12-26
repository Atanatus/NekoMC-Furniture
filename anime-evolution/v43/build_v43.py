"""CEL AURA. Original 64px architectural and natural full-block lamp textures; no model/light changes."""
import argparse,copy,hashlib,io,json,zipfile,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageColor,ImageFont
if not __debug__: raise RuntimeError('QA assertions required')
P='assets/minecraft/'
COLORS={'ochre':('#edcc71','#9e763d','#d5a74d','#fff3b1'), 'verdant':('#b7e7b1','#4b846d','#80bd86','#ecffe1'), 'pearlescent':('#e9cce9','#90689f','#c4a0ce','#fff0ff')}
def digest(p,alg='sha256'):return hashlib.new(alg,Path(p).read_bytes()).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def rgb(c):return ImageColor.getrgb(c) if isinstance(c,str) else c
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def poly(d,pts,fill): d.polygon(pts,fill=fill)
def lamp(on):
 im=Image.new('RGB',(64,64),'#4a3733');d=ImageDraw.Draw(im)
 # Industrial redstone lantern: fixed brass frame and inset four-panel aperture.
 d.rectangle((2,2,61,61),fill='#865b3d');d.rectangle((5,5,58,58),fill='#392e31')
 poly(d,[(2,2),(61,2),(57,6),(6,6),(6,57),(2,61)],'#b68a54')
 poly(d,[(61,2),(61,61),(2,61),(6,57),(57,57),(57,6)],'#503a32')
 d.rectangle((8,8,55,55),fill='#362b30')
 dark,mid,edge,hi=('#d6a64c','#ffda7c','#b97934','#fff5c3') if on else ('#735039','#986b40','#50382e','#c0945a')
 for y in (10,34):
  for x in (10,34):
   d.rounded_rectangle((x,y,x+19,y+19),radius=2,fill=edge)
   poly(d,[(x+2,y+2),(x+17,y+2),(x+17,y+15),(x+14,y+17),(x+2,y+17)],mid)
   poly(d,[(x+2,y+2),(x+17,y+2),(x+13,y+6),(x+6,y+6),(x+2,y+11)],hi)
   poly(d,[(x+2,y+17),(x+10,y+12),(x+17,y+12),(x+17,y+17)],dark)
 for x in (4,59):
  for y in (4,59): d.rectangle((x-1,y-1,x+1,y+1),fill='#d3ab73')
 return im

def frog(family,top):
 base,shadow,edge,hi=COLORS[family];im=Image.new('RGB',(64,64),edge);d=ImageDraw.Draw(im)
 # Soft natural luminous mineral: deep rim, stepped surface and broad highlight.
 d.rounded_rectangle((3,3,60,60),radius=8,fill=shadow)
 d.rounded_rectangle((5,5,58,58),radius=7,fill=base)
 if top:
  # Ring and unique central facet, rotated geometry independent of side shell.
  poly(d,[(9,18),(18,9),(45,9),(54,18),(54,45),(45,54),(18,54),(9,45)],edge)
  poly(d,[(13,21),(21,13),(42,13),(50,21),(50,42),(42,50),(21,50),(13,42)],base)
  poly(d,[(13,21),(21,13),(42,13),(46,17),(39,22),(25,22),(20,30),(13,31)],hi)
  poly(d,[(15,43),(26,45),(42,39),(50,29),(50,42),(42,50),(21,50)],mix(base,edge,.57))
  d.rounded_rectangle((25,25,38,38),radius=5,fill=mix(base,hi,.55))
 else:
  poly(d,[(8,11),(13,7),(48,7),(56,12),(56,51),(49,57),(13,57),(8,52)],base)
  poly(d,[(8,12),(13,7),(48,7),(52,12),(44,15),(19,15),(13,24),(8,28)],hi)
  poly(d,[(56,17),(56,51),(49,57),(13,57),(8,52),(24,49),(39,50),(48,43)],mix(base,edge,.62))
  # Narrow illuminated folds make vertical orientation legible without harsh stripes.
  poly(d,[(15,16),(20,14),(20,30),(16,37),(16,47),(12,44),(12,27)],mix(base,hi,.7))
  poly(d,[(42,19),(47,16),(47,40),(43,46),(43,53),(39,50),(39,27)],mix(base,edge,.48))
  d.line((27,10,37,10), fill=hi,width=2)
 return im

def sea_frame(i):
 im=Image.new('RGB',(64,64),'#466e75');d=ImageDraw.Draw(im)
 d.rectangle((2,2,61,61),fill='#6b9da0');d.rectangle((5,5,58,58),fill='#b9e8e2')
 poly(d,[(2,2),(61,2),(57,6),(6,6),(6,57),(2,61)],'#a5c9c4')
 poly(d,[(61,2),(61,61),(2,61),(6,57),(57,57),(57,6)],'#386369')
 d.rectangle((8,8,55,55),fill='#b2e2db')
 # Calm luminous ceramic crystal. Native five frames vary only central color, no moving edges.
 t=(0,.35,.72,1,.48)[i]; a=mix('#def6ea','#f9fff3',t); z=mix('#8ccfca','#bde9dc',t)
 poly(d,[(32,10),(53,31),(32,53),(10,32)],'#70b6ba')
 poly(d,[(32,12),(50,31),(32,50),(13,32)],a)
 poly(d,[(32,12),(50,31),(32,32),(13,32)],'#f5fff1')
 poly(d,[(13,32),(32,32),(32,50)],z)
 poly(d,[(32,32),(50,31),(32,50)],mix('#c3e9db','#ecfff1',t))
 d.line((7,7,56,7),fill='#e2f5e9',width=2);d.line((7,7,7,56),fill='#e2f5e9',width=2)
 return im

def crystal():
 im=Image.new('RGB',(64,64),'#75442f');d=ImageDraw.Draw(im)
 # Amber shards, large planar facets with controlled charcoal-amber seams.
 shapes=[([(0,2),(14,0),(23,11),(19,26),(4,30),(0,21)],'#e4ae52','#ffe8a0','#b96d36'), ([(25,0),(43,0),(48,13),(41,25),(25,21),(22,10)],'#edbd60','#fff1b1','#c5833d'), ([(49,0),(63,0),(63,24),(52,27),(44,18)],'#d49344','#ffda83','#a65d2e'), ([(0,34),(15,29),(23,35),(22,53),(9,62),(0,55)],'#efbc63','#fff1aa','#be7737'), ([(26,26),(41,28),(49,39),(40,53),(25,52),(20,38)],'#f6cb70','#fff7bc','#cc8b43'), ([(52,30),(63,27),(63,47),(57,58),(43,55),(45,43)],'#d99e49','#ffde90','#a96332'), ([(17,58),(35,55),(47,63),(14,63)],'#e7ad52','#ffe4a0','#b76a34'), ([(52,59),(63,52),(63,63),(48,63)],'#efc16b','#fff1ac','#c1833d')]
 for pts,base,hi,shade in shapes:
  poly(d,pts,base);cx=sum(x for x,y in pts)//len(pts);cy=sum(y for x,y in pts)//len(pts)
  poly(d,[pts[0],pts[1],(cx,cy),pts[-1]],hi)
  span=pts[2:];poly(d,[*span,(cx,cy)],shade if len(span)>2 else base)
  d.line([pts[0],pts[1]],fill=hi,width=2)
 return im

def shroom():
 im=Image.new('RGB',(64,64),'#b85c35');d=ImageDraw.Draw(im)
 # Organic honey membrane with flat illustrative shadows and softly rounded pores.
 for x,y,w,h in [(-5,5,19,17),(12,-4,23,19),(39,-4,25,22),(53,18,18,24),(0,26,22,17),(26,16,24,29),(9,46,22,22),(36,48,21,20),(57,46,17,20)]:
  d.rounded_rectangle((x,y,x+w,y+h),radius=7,fill='#dc8b45')
  d.rounded_rectangle((x+2,y+2,x+w-2,y+h-2),radius=6,fill='#f4bb63')
  poly(d,[(x+4,y+4),(x+w-5,y+4),(x+w-9,y+8),(x+7,y+9),(x+4,y+13)],'#ffe1a0')
  d.ellipse((x+w//2-2,y+h//2-2,x+w//2+2,y+h//2+2),fill='#e9a14c')
  d.arc((x+2,y+2,x+w-2,y+h-2),0,100,fill='#c77538',width=2)
 return im

def images():
 d={'glowstone':crystal(),'shroomlight':shroom(),'redstone_lamp':lamp(False),'redstone_lamp_on':lamp(True)}
 sea=Image.new('RGB',(64,320))
 for i in range(5):sea.paste(sea_frame(i),(0,i*64))
 d['sea_lantern']=sea
 for n in COLORS:
  for face in ('side','top'):d[n+'_froglight_'+face]=frog(n,face=='top')
 return {P+'textures/block/'+k+'.png':v for k,v in d.items()}
def canonical():
 im=images();zpath=Path(__file__).with_name('CEL-AURA-v43-Original.zip')
 if not zpath.exists():return {k:png(v) for k,v in im.items()}
 with zipfile.ZipFile(zpath) as z:
  assert set(z.namelist())==set(im) and z.testzip() is None
  data={k:z.read(k) for k in im}
 for k,v in im.items():assert Image.open(io.BytesIO(data[k])).convert('RGB').tobytes()==v.tobytes(),k
 return data

def structural_checks():
 a,b=lamp(False),lamp(True)
 assert all(a.getpixel((x,y))==b.getpixel((x,y)) for x in range(64) for y in range(64) if x<8 or x>=56 or y<8 or y>=56)
 mean=lambda im:sum(sum(p) for p in im.getdata())/(im.width*im.height*3)
 assert mean(b.crop((10,10,54,54)))>1.5*mean(a.crop((10,10,54,54)))
 frames=[sea_frame(i) for i in range(5)]
 assert len({f.tobytes() for f in frames})==5
 for f in frames[1:]:assert all(frames[0].getpixel((x,y))==f.getpixel((x,y)) for x in range(64) for y in range(64) if x<8 or x>=56 or y<8 or y>=56)
 ims=images();assert len(ims)==len({v.tobytes() for v in ims.values()})==11
 for k,v in ims.items():
  assert v.size==(64,320 if 'sea_lantern' in k else 64)
  assert len(set(v.resize((16,80 if 'sea_lantern' in k else 16),Image.Resampling.NEAREST).getdata()))>=6
 return True

def preview(path):
 im=Image.new('RGB',(1032,790),'#25313d');d=ImageDraw.Draw(im)
 f=ImageFont.truetype('DejaVuSans.ttf',14);big=ImageFont.truetype('DejaVuSans.ttf',26)
 d.text((16,10),'NEKOMC / CEL AURA v43',font=big,fill='white');d.text((16,46),'Original full-block lighting surfaces • 64 px artwork • no shader or simulated light',font=f,fill='#c5d3d9')
 for i,(k,v) in enumerate(images().items()):
  x=12+(i%4)*255;y=80+(i//4)*231;d.rounded_rectangle((x,y,x+244,y+218),radius=8,fill='#3a4651');d.text((x+10,y+8),Path(k).stem.replace('_',' '),font=f,fill='white')
  if 'sea_lantern' in k:
   for j in range(5):im.paste(v.crop((0,j*64,64,(j+1)*64)).resize((42,42),Image.Resampling.NEAREST),(x+9+j*46,y+51))
   im.paste(v.crop((0,0,64,64)).resize((104,104),Image.Resampling.NEAREST),(x+70,y+101))
  else:
   im.paste(v.resize((144,144),Image.Resampling.NEAREST),(x+14,y+42));im.paste(v.resize((16,16),Image.Resampling.NEAREST).resize((48,48),Image.Resampling.NEAREST),(x+180,y+90))
 im.save(path)

def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source.resolve()!=out.resolve()
 if expected_sha:assert digest(source)==expected_sha
 structural_checks();codes=canonical();repl={};checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist())==12574 and s.testzip() is None
  assert 'CEL WAX v42' in json.loads(s.read('pack.mcmeta'))['pack']['description']
  eff=lambda k:s.read(k) if k in names else n.read(k)
  targets=('froglight','redstone_lamp','sea_lantern','glowstone','shroomlight')
  definitions=[k for k in nn if k.endswith('.json') and any(w in k for w in targets) and k.startswith((P+'models/block/',P+'models/item/',P+'items/',P+'blockstates/'))]
  assert len(definitions)==27,len(definitions)
  for k in definitions:assert json.loads(eff(k))==json.loads(n.read(k)),k
  for k,data in codes.items():
   assert k in names&nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');ni=Image.open(io.BytesIO(n.read(k))).convert('RGBA');new=Image.open(io.BytesIO(data)).convert('RGBA')
   assert new.size==(ni.width*4,ni.height*4),k
   assert set(ni.getchannel('A').tobytes())==set(old.getchannel('A').tobytes())==set(new.getchannel('A').tobytes())=={255},k
   if 'sea_lantern' in k:
    assert ni.size==(16,80) and json.loads(eff(k+'.mcmeta'))==json.loads(n.read(k+'.mcmeta'))=={'animation':{'frametime':5}}
   else:assert k+'.mcmeta' not in names|nn
   assert new.tobytes()!=old.resize(new.size,Image.Resampling.NEAREST).tobytes(),k
   repl[k]=data;checks.append({'texture':k,'width':new.width,'height':new.height,'alpha':'opaque','sha256':hashlib.sha256(data).hexdigest()})
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL AURA v43 | original full-block lighting artwork'
  repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(preview_path)
 return dict(status='PASS_OFFLINE',lamp_textures=11,native_definitions=len(definitions),exact_opaque=11,sea_frames=5,changed_entries=12,total_entries=12574,pack_sha256=digest(out),pack_sha1=digest(out,'sha1'),lamps=checks)

def main():
 p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--client',required=True);p.add_argument('--output',required=True);p.add_argument('--qa',required=True);p.add_argument('--preview');p.add_argument('--expected-sha');a=p.parse_args();q=apply(a.base,a.client,a.output,a.expected_sha,a.preview);Path(a.qa).write_text(json.dumps(q,indent=2));print('PASS',q['pack_sha256'])
if __name__=='__main__':main()
