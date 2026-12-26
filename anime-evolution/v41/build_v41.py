"""CEL FAÏENCE: original modular glazed ceramics, unchanged native rotations and arrow semantics."""
import argparse,copy,hashlib,io,json,math,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageColor
if not __debug__:raise RuntimeError('QA assertions required')
P='assets/minecraft/'
# Each color is a purposeful ceramic design, not a dye applied to a shared bitmap.
# Pale field / middle glaze / shadow line / accent / highlight, shape and scale.
S={
'white':('#e9e9d8','#9abcb8','#628986','#c7aa79','#fcfaf2','lotus',44),
'light_gray':('#bac9c6','#789b9b','#526b75','#e5e1ce','#f4f3eb','arch',46),
'gray':('#48545f','#687782','#293844','#918574','#a7b0b4','deco',43),
'black':('#211c28','#462330','#131722','#704a43','#a07159','fan',37),
'brown':('#83725b','#a99170','#4e3e38','#c2ad86','#d4bf96','star',42),
'red':('#b5494e','#76313b','#4a2939','#dc846a','#f7b19a','petal',41),
'orange':('#d18f55','#9e7246','#684a42','#f2d394','#f8e9ba','arch',39),
'yellow':('#f0d47a','#d2a44e','#a3783e','#ffe8a6','#fff5c8','sun',48),
'lime':('#b2c65a','#72943e','#576f36','#d9e8a1','#edf1bb','leaf',45),
'green':('#8ca052','#556a3f','#384f38','#c7ce86','#e5dfae','lotus',39),
'cyan':('#3b838b','#306975','#263f52','#78b8b2','#b9dfd3','diamond',43),
'light_blue':('#7cb4d5','#4f83b3','#385c8a','#c3e3ed','#e6f4f6','wave',48),
'blue':('#30417e','#263765','#1d2949','#5a7eaa','#91b6d0','star',41),
'purple':('#5d397e','#47275f','#2b1f43','#9272a0','#b79dbc','fan',45),
'pink':('#e2a2b3','#c97c96','#965a78','#f7d8d2','#fff1e0','petal',49),
'magenta':('#ca70b9','#9b4c91','#642c67','#f3c1dc','#ffe5ec','arrow',0)}
def digest(p,alg='sha256'):return hashlib.new(alg,Path(p).read_bytes()).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def norm_radius(x,y,shape):
 r=math.hypot(x,y);t=math.atan2(y,x)
 if shape=='lotus':return r/(1+.17*math.cos(8*t))
 if shape=='petal':return r/(1-.15*math.cos(4*t))
 if shape=='arch':return max(x,y)*.42+r*.58
 if shape=='deco':return max(x,y)*.71+r*.29
 if shape=='fan':return r/(1+.10*math.cos(12*t))
 if shape=='star':return r/(1+.25*math.cos(8*t))
 if shape=='sun':return r/(1+.12*math.cos(16*t))
 if shape=='leaf':return r/(1-.22*math.cos(4*t))
 if shape=='diamond':return (x+y)*.72
 if shape=='wave':return r/(1+.085*math.cos(12*t))
 raise ValueError(shape)
def arrow():
 bg,mid,shadow,accent,hi,_,_=S['magenta']
 im=Image.new('RGB',(64,64),bg);d=ImageDraw.Draw(im)
 # Distinct geometric wayfinding tile, directional arrow points up in source UV.
 for x in (4,53):
  d.rounded_rectangle((x,4,x+6,59),2,fill=mid)
  d.line((x+1,5,x+1,58),fill=accent,width=1)
 d.polygon([(32,2),(61,30),(61,35),(42,35),(42,59),(21,59),(21,35),(2,35),(2,30)],fill=shadow)
 d.polygon([(32,6),(55,29),(38,29),(38,55),(26,55),(26,29),(9,29)],fill=accent)
 d.polygon([(32,9),(48,26),(35,26),(35,49),(29,49),(29,26),(15,26)],fill=hi)
 d.line([(15,26),(32,9),(40,17)],fill='#fff5f5',width=2)
 d.line((27,55,37,55),fill=mid,width=2)
 return im
def render(name):
 if name=='magenta':return arrow()
 bg,mid,shadow,accent,hi,shape,R=S[name];cols=list(map(ImageColor.getrgb,(bg,mid,shadow,accent,hi)))
 im=Image.new('RGB',(64,64));pix=im.load()
 for y in range(64):
  for x in range(64):
   # Absolute corner distances, symmetric under diagonal exchange for exact rotated edge match.
   xx=63-x;yy=63-y;q=norm_radius(xx,yy,shape);t=math.atan2(yy,xx)
   opp=norm_radius(x,y,'diamond' if shape in ('lotus','petal','leaf') else 'arch')
   col=cols[0]
   # A broad corner medallion. Every contour has a one-to-two-pixel shadow and a glaze highlight.
   if q<=R+3:col=cols[2]
   if q<=R+1:col=cols[3]
   if q<=R-4:col=cols[0]
   if q<=R-7:col=cols[1]
   if q<=R*.56+2:col=cols[2]
   if q<=R*.56:col=cols[3]
   if q<=R*.44:col=cols[4]
   if q<=R*.20+1:col=cols[2]
   if q<=R*.20-1:col=cols[1]
   if q<=R*.09:col=cols[4]
   # Individual shape accents: rays, narrow fan chords, deco steps, and petal centers.
   if shape=='sun' and R*.59<q<R*.87 and abs(math.sin(8*t))<.20:col=cols[4]
   elif shape in ('fan','deco') and R*.58<q<R*.83 and abs(math.sin(6*t))<.13:col=cols[3]
   elif shape in ('lotus','petal','leaf') and R*.62<q<R*.84 and abs(math.cos(4*t))<.17:col=cols[4]
   elif shape in ('arch','wave') and R*.58<q<R*.8 and abs(q-(R*.70+2*math.cos(8*t)))<1.6:col=cols[4]
   elif shape in ('star','diamond') and R*.60<q<R*.83 and abs(math.sin(4*t))<.14:col=cols[3]
   # Interstitial accent at opposite corner forms a second smaller medallion between motifs.
   r2=R*.38
   if opp<=r2+1:col=cols[2]
   if opp<=r2-1:col=cols[1]
   if opp<=r2*.57:col=cols[3]
   if opp<=r2*.30:col=cols[4]
   # Unique broad field inlay in the two otherwise blank corners, independent of copied native patterns.
   d=min(math.hypot(63-x,y),math.hypot(x,63-y))
   if R*.13<d<R*.18:col=cols[1]
   if d<=R*.09:col=cols[3]
   pix[x,y]=col
 # Eliminate floating-point near-threshold asymmetry, using original artwork only.
 for y in range(64):
  for x in range(y):pix[y,x]=pix[x,y]
 return im
def canonical():
 ims={P+'textures/block/'+n+'_glazed_terracotta.png':render(n) for n in S}
 p=Path(__file__).with_name('CEL-FAIENCE-v41-Original.zip')
 if not p.exists():return {k:png(i) for k,i in ims.items()}
 with zipfile.ZipFile(p) as z:
  assert set(z.namelist())==set(ims)
  data={k:z.read(k) for k in ims}
 for k,im in ims.items():assert Image.open(io.BytesIO(data[k])).convert('RGB').tobytes()==im.tobytes()
 return data
def mosaic(im):
 p=Image.new('RGB',(128,128))
 for xy,t in [((0,0),im),((64,0),im.transpose(Image.Transpose.ROTATE_270)),((0,64),im.transpose(Image.Transpose.ROTATE_90)),((64,64),im.transpose(Image.Transpose.ROTATE_180))]:p.paste(t,xy)
 return p
def verify_mosaic(im):
 assert im.size==(64,64) and im.mode=='RGB'
 p=mosaic(im)
 assert all(p.getpixel((63,y))==p.getpixel((64,y)) for y in range(128)) and all(p.getpixel((x,63))==p.getpixel((x,64)) for x in range(128))
 assert all(p.getpixel((0,y))==p.getpixel((127,y)) for y in range(128)) and all(p.getpixel((x,0))==p.getpixel((x,127)) for x in range(128))
 assert len({im.transpose(t).tobytes() for t in (Image.Transpose.ROTATE_90,Image.Transpose.ROTATE_180,Image.Transpose.ROTATE_270)}|{im.tobytes()})==4
def arrow_profile(im,scale):
 a=im.resize((scale,scale),Image.Resampling.NEAREST);cols={ImageColor.getrgb(S['magenta'][3]),ImageColor.getrgb(S['magenta'][4]),(255,245,245)}
 # Central glyph isolated from fixed edge inlays by excluding their lateral strip.
 counts=[sum(a.getpixel((x,y)) in cols for x in range(int(.15*scale),int(.85*scale))) for y in range(scale)]
 upper=max(counts[:scale//2]);lower=max(counts[scale//2:]);assert upper>=lower*1.6,(scale,counts)
 assert counts[int(scale*.17)]>0 and counts[int(scale*.80)]>0
 return counts
def native_arrow(im):
 # Measure the original local arrow outline (no native pixels used in the original art).
 a=im.convert('RGB');assert a.size==(16,16)
 rows=[[x for x in range(16) if a.getpixel((x,y))[1]>140] for y in (0,3,6,12)]
 assert all(rows)
 spans=[max(x)-min(x) for x in rows]
 assert spans[0]<=4 and spans[1]>spans[0] and spans[2]>=14 and spans[3]<=6,spans
 return spans
def preview(path):
 p=Image.new('RGB',(1184,850),'#293542');d=ImageDraw.Draw(p);f=ImageFont.truetype('DejaVuSans.ttf',14);b=ImageFont.truetype('DejaVuSans.ttf',24)
 d.text((16,8),'NEKOMC / CEL FAIENCE v41 — original modular ceramics',fill='white',font=b)
 d.text((16,38),'Single tile / 2x2 rotations / original 16px sampling',fill='#bbd0dc',font=f)
 for j,(n,v) in enumerate(S.items()):
  x=10+j%4*293;y=65+j//4*195;d.rounded_rectangle((x,y,x+283,y+185),8,fill='#435161')
  d.text((x+8,y+7),n.replace('_',' ')+' / '+v[-2],fill='white',font=f)
  a=render(n);big=a.resize((80,80),Image.Resampling.NEAREST);p.paste(big,(x+8,y+31));small=a.resize((16,16),Image.Resampling.NEAREST);p.paste(small,(x+11,y+122));p.paste(small.resize((48,48),Image.Resampling.NEAREST),(x+34,y+117))
  if n=='magenta':
   m=Image.new('RGB',(128,128));m.paste(a,(0,0));m.paste(a.transpose(Image.Transpose.ROTATE_270),(64,0));m.paste(a.transpose(Image.Transpose.ROTATE_90),(0,64));m.paste(a.transpose(Image.Transpose.ROTATE_180),(64,64))
  else:m=mosaic(a)
  p.paste(m.resize((148,148),Image.Resampling.NEAREST),(x+115,y+29))
 p.save(path)
def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source.resolve()!=out.resolve()
 if expected_sha:assert digest(source)==expected_sha
 codes=canonical();repl={};checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist())==12574 and s.testzip() is None
  assert 'CEL TRANSIT v40' in json.loads(s.read('pack.mcmeta'))['pack']['description']
  eff=lambda k:s.read(k) if k in names else n.read(k)
  defs=0
  for k in (P+'models/block/template_glazed_terracotta.json',P+'models/block/cube.json'):
   assert json.loads(eff(k))==json.loads(n.read(k));defs+=1
  for name in S:
   k=P+'textures/block/'+name+'_glazed_terracotta.png';assert k in names&nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');ni=Image.open(io.BytesIO(n.read(k))).convert('RGBA');im=Image.open(io.BytesIO(codes[k]));assert old.size==im.size==(64,64) and ni.size==(16,16) and im.mode=='RGB'
   assert set(old.getchannel('A').tobytes())==set(ni.getchannel('A').tobytes())=={255}
   if name=='magenta':
    native_arrow(ni)
    for scale in (64,16):arrow_profile(im,scale)
   else:verify_mosaic(im)
   lum=lambda px:.2126*px[0]+.7152*px[1]+.0722*px[2]
   prior=sum(map(lum,old.getdata()))/4096;after=sum(map(lum,im.getdata()))/4096
   assert .71<=after/prior<=1.30,(name,prior,after)
   model='minecraft:block/'+name+'_glazed_terracotta'
   for folder in ('blockstates','items','models/block'):
    k1=P+folder+'/'+name+'_glazed_terracotta.json';assert json.loads(eff(k1))==json.loads(n.read(k1));defs+=1
   bs=json.loads(eff(P+'blockstates/'+name+'_glazed_terracotta.json'))['variants']
   assert {f:v.get('y',0) for f,v in bs.items()}=={'facing=east':270,'facing=north':180,'facing=south':0,'facing=west':90} and all(v['model']==model for v in bs.values())
   assert json.loads(eff(P+'models/block/'+name+'_glazed_terracotta.json'))['textures']=={'pattern':model}
   assert im.convert('RGBA').tobytes()!=old.tobytes()
   repl[k]=codes[k];checks.append({'name':name,'pattern':S[name][-2],'opaque':True,'luma_ratio':round(after/prior,3),'mosaic_exact':name!='magenta','up_arrow':name=='magenta','sha256':hashlib.sha256(codes[k]).hexdigest()})
  assert len({hashlib.sha256(b).hexdigest() for b in repl.values()})==16
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL FAIENCE v41 | original glazed ceramic patterns'
  repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(preview_path)
 return {'status':'PASS_OFFLINE','version':41,'glazed_textures':16,'mosaics':15,'directional_arrow':1,'native_definitions':defs,'native_model_changes':0,'total_entries':len(names),'changed_entries':len(repl),'other_entries_unchanged':len(names)-len(repl),'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending Minecraft','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2));print(q)
 if a.overlay:
  data=canonical()
  with zipfile.ZipFile(a.overlay,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in data.items():z.writestr(k,v)
