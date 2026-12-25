"""NekoMC CEL ATMOS v24: original water, celestials and weather/effect sprites.
Keep native animation metadata, phase semantics, tinting, particle definitions and all models.
"""
import argparse,copy,hashlib,io,json,math,random,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
E='assets/minecraft/textures/environment/'
P='assets/minecraft/textures/particle/'
B='assets/minecraft/textures/block/'
STATE='assets/minecraft/blockstates/petrified_oak_slab.json'
PHASES={'new_moon':(0,1),'waxing_crescent':(.25,1),'first_quarter':(.5,1),'waxing_gibbous':(.75,1),'full_moon':(1,1),'waning_gibbous':(.75,-1),'third_quarter':(.5,-1),'waning_crescent':(.25,-1)}
def digest(path,alg='sha256'):
 h=hashlib.new(alg)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def image(a):return Image.fromarray(np.uint8(np.clip(a,0,255)),'RGBA')
def moon(frac,side):
 yy,xx=np.mgrid[0:128,0:128];x=xx-63.5;y=yy-63.5;r=24.8
 disk=x*x+y*y<=r*r;xs=np.sqrt(np.maximum(0,r*r-y*y));lit=disk&(side*x>=(1-2*frac)*xs) if frac>0 else np.zeros(disk.shape,bool)
 a=np.zeros((128,128,4),dtype=np.uint8);a[:,:,3]=255
 # Black space is intentional: native celestial shader composites this additively.
 a[disk,:3]=(8,11,17)
 light=np.where((x+.48*y)<-7,1,np.where((x+.48*y)>16,-1,0))
 for v,col in [(-1,(187,210,226)),(0,(225,236,237)),(1,(249,247,228))]:
  a[lit&(light==v),:3]=col
 # Original restrained crater shapes; sculpted, not noisy.
 for cx,cy,rx,ry in [(-10,-8,5.1,3.8),(9,4,7.3,5.1),(2,-15,3.7,2.4),(-4,12,4.0,2.7),(15,-7,3.3,2.8)]:
  q=((x-cx)/rx)**2+((y-cy)/ry)**2
  a[lit&(q<1),:3]=(163,190,211)
  a[lit&(q>.72)&(q<1)&(y<cy),:3]=(217,232,237)
 edge=disk&(x*x+y*y>(r-1.6)**2)
 a[lit&edge,:3]=(244,249,241)
 # Quiet rim on a new moon, below bright-mask threshold.
 a[edge&~lit,:3]=(15,19,25)
 return image(a)
def sun():
 y,x=np.mgrid[0:128,0:128];d=np.hypot(x-63.5,y-63.5);a=np.zeros((128,128,4));a[:,:,3]=255
 a[d<=43,:3]=(10,6,2)
 a[d<=36,:3]=(35,21,6)
 a[d<=31.5,:3]=(248,193,101);a[d<=29,:3]=(255,237,182);a[d<=25,:3]=(255,248,213)
 # Broad warm crescent across the bottom, distinct cel plane.
 mask=(d<29)&(y>75+0.12*(x-64));a[mask,:3]=(255,220,146)
 return image(a)
def water_frame(i,flow=False):
 y,x=np.mgrid[0:64,0:64];x=(x+.5)/64;y=(y+.5)/64;t=i/32;tau=2*math.pi
 # Periodic spatial and temporal harmonics; long irregular caustics, no random per-frame jitter.
 if flow:
  f=np.sin(tau*(2*y+t+.18*np.sin(tau*(x+t))))+.38*np.sin(tau*(3*x+y-t))
  g=np.sin(tau*(3*y-t+.22*np.sin(tau*2*x)))+.25*np.sin(tau*(x-2*t))
 else:
  f=np.sin(tau*(x+y+.24*np.sin(tau*(2*x+t))+t))+.46*np.sin(tau*(2*y-x-t))
  g=np.sin(tau*(2*x-y+.18*np.sin(tau*(y+t))-t))+.28*np.sin(tau*(x+2*y+t))
 # Three clean values plus narrow anti-alias at wave crests.
 base=np.where(f<-.45,144,np.where(f>.65,169,157)).astype(float)
 crest=np.clip((.19-np.abs(g+.13*f))/.14,0,1)
 glint=np.clip((.07-np.abs(g+.13*f))/.07,0,1)*np.clip((f+.12)/.65,0,1)
 lum=base+crest*43+glint*22
 alpha=72+np.where(f<-.45,4,0)+crest*69+glint*30
 return image(np.stack((lum,lum,lum,alpha),axis=-1))
def water_sheet(flow):
 im=Image.new('RGBA',(64,2048))
 for i in range(32):im.paste(water_frame(i,flow),(0,i*64))
 return im
def water_overlay():
 a=np.asarray(water_frame(0,False)).copy();a[:,:,3]=180;a[:,:,:3]=np.uint8(154+(a[:,:,:3].astype(float)-154)*.48)
 return image(a)
def sprite(draw,sz=32):
 # supersampled original silhouettes, smooth edge for translucent particle renderer
 scale=4;im=Image.new('RGBA',(sz*scale,sz*scale));d=ImageDraw.Draw(im)
 def poly(pts,col):d.polygon([(round(x*scale),round(y*scale)) for x,y in pts],fill=col)
 def ell(box,col,outline=None,width=1):d.ellipse(tuple(round(x*scale) for x in box),fill=col,outline=outline,width=max(1,round(width*scale)))
 def line(pts,col,width=1):d.line([(round(x*scale),round(y*scale)) for x,y in pts],fill=col,width=max(1,round(width*scale)),joint='curve')
 draw(poly,ell,line)
 return im.resize((sz,sz),Image.Resampling.LANCZOS)
def bubble(white=False):
 def draw(p,e,l):
  c=(223,230,232,210) if white else (104,210,242,210)
  d=(186,195,198,150) if white else (56,140,202,165)
  e((6.3,6.3,25.7,25.7),(0,0,0,0),d,1.9);e((7,7,25,25),(0,0,0,0),c,1.1)
  l([(9,14),(10,10),(14,8)],(247,252,252,255),1.5)
  l([(22,20),(21,23),(17,24)],c,1.2)
 return sprite(draw)
def splash(i):
 def draw(p,e,l):
  # Native order, tiny foreground splashes, progressively splayed drops.
  configurations=[[(16,12,2.2,5.2),(11,19,1.4,2.8),(21,20,1.3,2.6)],[(12,13,1.9,3.8),(21,17,1.5,3.1)],[(10,17,1.3,2.1),(22,18,1.1,2.2)],[(13,21,1.2,1.6),(20,21,1.4,1.5)]]
  for x,y,rx,ry in configurations[i]:
   p([(x,y-ry),(x+rx*.75,y-ry*.25),(x+rx,y+ry*.35),(x,y+ry),(x-rx,y+ry*.3),(x-rx*.6,y-ry*.15)],(74,157,218,231))
   l([(x-.5,y-ry*.15),(x-.6,y+ry*.28)],(210,247,252,255),.8)
 return sprite(draw)
def pop(i):
 def draw(p,e,l):
  r=7.8+i*1.35;alpha=230-i*24
  for k in range(6-i//2):
   a=math.tau*k/6+i*.35;x=16+math.cos(a)*r;y=16+math.sin(a)*r
   # discontinuous water glints disperse along the original life stages
   l([(x-math.sin(a)*1.5,y+math.cos(a)*1.5),(x,y),(x+math.sin(a)*1.4,y-math.cos(a)*1.4)],(157,220,244,alpha),1.5 if i<2 else 1)
 return sprite(draw)
def drip(kind):
 def draw(p,e,l):
  if kind=='drip_land':
   e((11,14,21,18),(218,218,218,210));l([(12,15),(16,14),(20,15)],(250,250,250,250),.8)
  elif kind=='drip_hang':
   p([(16,9),(20,15),(19,20),(16,22),(13,20),(12,15)],(190,190,190,240));l([(15,13),(14,17)],(243,243,243,255),1)
  else:
   p([(16,7),(19,15),(20,19),(17,23),(13,22),(12,18),(14,13)],(195,195,195,241));l([(15,14),(14,18)],(247,247,247,255),1)
 return sprite(draw)
def weather(snow=False):
 im=Image.new('RGBA',(64,256));d=ImageDraw.Draw(im);r=random.Random(89 if snow else 88)
 for i in range(15 if snow else 13):
  x=r.randrange(64);y=r.randrange(256)
  for dx in (-64,0,64):
   for dy in (-256,0,256):
    px=x+dx;py=y+dy
    if snow:
     col=(241,247,255,r.randint(93,165));d.ellipse((px,py,px+2,py+2),fill=col)
     if i%4==0:d.line((px-1,py+1,px+3,py+1),fill=col);d.line((px+1,py-1,px+1,py+3),fill=col)
    else:
     length=18+(i*7)%17;col=(176,212,247,60+(i*9)%64)
     d.line((px,py,px,py+length),fill=col,width=1)
 return im
def create():
 a={E+'celestial/sun.png':sun(),B+'water_still.png':water_sheet(False),B+'water_flow.png':water_sheet(True),B+'water_overlay.png':water_overlay(),E+'rain.png':weather(),E+'snow.png':weather(True)}
 for phase,(frac,side) in PHASES.items():a[E+'celestial/moon/'+phase+'.png']=moon(frac,side)
 a[P+'bubble.png']=bubble();a[P+'bubble_white.png']=bubble(True)
 for i in range(4):a[P+f'splash_{i}.png']=splash(i)
 for i in range(5):a[P+f'bubble_pop_{i}.png']=pop(i)
 for k in ('drip_hang','drip_fall','drip_land'):a[P+k+'.png']=drip(k)
 return a
def apply(source,native,out,expected_sha=None,preview=None,compare=None):
 source,native,out=map(Path,(source,native,out));assert source.resolve()!=out.resolve() and not out.exists()
 if expected_sha:assert digest(source)==expected_sha
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as nat:
  names=set(src.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None
  art=create();rep={};qa=[]
  for key,im in art.items():
   assert key in names and key in nat.namelist()
   old=Image.open(io.BytesIO(src.read(key))).convert('RGBA');a=np.asarray(im);b=np.asarray(old)
   assert im.width%16==0 and im.height%16==0
   if 'water_' in key:
    assert a.shape==b.shape and np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,1],a[:,:,2])
    if 'overlay' in key:assert np.array_equal(a[:,:,3],b[:,:,3])
    else:
     assert im.size==(64,2048) and key+'.mcmeta' in names and 65<=a[:,:,3].min()<100 and 110<a[:,:,3].max()<=200
     assert abs(float(a[:,:,3].mean())-float(b[:,:,3].mean()))<14
     fs=a.reshape(32,64,64,4).astype(float);steps=np.abs(np.roll(fs,-1,axis=0)-fs).mean((1,2,3))
     assert steps[-1]<=max(steps[:-1])*1.15 and max(steps)<18
     seams=np.abs(fs[:,:,0]-fs[:,:,-1]).mean();neighbors=np.abs(fs[:,:,1:]-fs[:,:,:-1]).mean()
     assert seams<max(2,neighbors*2.5),(key,seams,neighbors)
   elif '/celestial/' in key:
    assert im.size==old.size==(128,128) and np.all(a[:,:,3]==255)
    if '/moon/' in key:
     phase=key.rsplit('/',1)[1][:-4];frac,side=PHASES[phase];bright=a[:,:,:3].max(2)>55
     if 0<frac<1:
      l,r=bright[:,:64].sum(),bright[:,64:].sum();assert (r>l)==(side==1)
      # Same orientation as the official native asset (not the older mirrored artwork).
      na=np.asarray(Image.open(io.BytesIO(nat.read(key))).convert('RGBA'))[:,:,:3].max(2)>55
      assert (na[:,na.shape[1]//2:].sum()>na[:,:na.shape[1]//2].sum())==(side==1)
     assert abs(float(bright.mean())-frac*(math.pi*24.8**2/128**2))<.006
   elif key.startswith(P):
    assert im.size==(32,32) and 0<=a[:,:,3].min()<a[:,:,3].max() and np.count_nonzero(a[:,:,3]>32)>3
    if '/drip_' in key:assert np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,1],a[:,:,2]),key
    assert key+'.mcmeta' not in names
   else:
    assert im.size==old.size==(64,256) and 0<a[:,:,3].mean()<5
   data=png(im);assert data!=src.read(key);rep[key]=data
   qa.append({'name':key,'old_size':list(old.size),'new_size':list(im.size),'alpha_min':int(a[:,:,3].min()),'alpha_max':int(a[:,:,3].max()),'alpha_mean':round(float(a[:,:,3].mean()),2)})
  assert json.loads(src.read(STATE))['variants']['type=double,waterlogged=false']['model']=='nekomc:block/asfalto_portuario'
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL ATMOS v24 | animated caustics, lunar phases and weather';rep['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),rep[info.filename] if info.filename in rep else src.read(info.filename))
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names
   assert all(dst.read(k)==src.read(k) for k in names if k not in rep)
   assert all(dst.read(k)==v for k,v in rep.items())
  if preview:
   sheet=Image.new('RGB',(960,760),'#15283d');d=ImageDraw.Draw(sheet);d.text((20,12),'NEKOMC CEL ATMOS v24 | Original textures / illustrative water tint',fill='white')
   for i,(phase,_) in enumerate(PHASES.items()):
    x=i*118+4;im=art[E+'celestial/moon/'+phase+'.png'];sheet.paste(im.resize((112,112)),(x,35));d.text((x,151),phase.replace('_',' '),fill='white')
   sheet.paste(art[E+'celestial/sun.png'],(10,180));d.text((14,314),'sun',fill='white')
   for j,flow in enumerate((False,True)):
    for i,frame in enumerate((0,8,16,24)):
     a=np.asarray(water_frame(frame,flow)).astype(float);l=a[:,:,0]/255.;rgb=np.stack((l*100,l*190,l*240),-1)
     tile=Image.fromarray(np.uint8(rgb),'RGB').resize((92,92),Image.Resampling.BICUBIC)
     sheet.paste(tile,(180+i*105,185+j*120));d.text((180+i*105,280+j*120),('flow' if flow else 'still')+f' {frame}',fill='white')
   for i,key in enumerate(k for k in art if k.startswith(P)):
    x=(i%8)*116+12;y=458+(i//8)*126;im=art[key].resize((92,92),Image.Resampling.NEAREST);sheet.paste(im,(x,y),im);d.text((x,y+96),key.rsplit('/',1)[1][:-4],fill='white')
   sheet.save(preview)
 return {'status':'PASS','original_textures':len(art),'water_animated_frames':64,'water_frame_count_preserved':True,'water_tint_neutral':True,'overlay_alpha_exact':True,'moon_phases':8,'corrected_phase_orientation_count':6,'particle_textures':sum(k.startswith(P) for k in art),'weather_textures':2,'native_models_changed':0,'blockstates_changed':0,'entries_changed':len(rep),'total_entries':len(names),'road_binding_preserved':True,'world_changes':0,'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending client','checks':qa}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}))

