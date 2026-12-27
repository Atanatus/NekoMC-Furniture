"""CEL CIRCUIT v44 - original copper bulb family; all four visual states per oxidation."""
import argparse,copy,hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageColor
if not __debug__: raise RuntimeError('QA assertions required')
P='assets/minecraft/'
FAMILIES={
 'copper_bulb':('#bd704e','#e7a477','#813f36','#57322e','#fff1ad','#f4be65','#bc703c','#80513b'),
 'exposed_copper_bulb':('#ac8861','#d4b68a','#537b65','#4a5140','#ffe3a1','#d8af64','#9f7545','#765944'),
 'weathered_copper_bulb':('#579a88','#93c2a8','#356c69','#2c5150','#d3de9b','#acb677','#7b8b59','#586b59'),
 'oxidized_copper_bulb':('#398c84','#77bbac','#215d60','#244649','#a9d8bd','#79a59a','#507e78','#456760'),
}
STATES=((False,False),(False,True),(True,False),(True,True))
def path(f,lit,powered):return P+'textures/block/'+f+('_lit' if lit else '')+('_powered' if powered else '')+'.png'
def digest(p,alg='sha256'):return hashlib.new(alg,Path(p).read_bytes()).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def rgb(s):return ImageColor.getrgb(s)
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def bulb(f,lit,powered):
 metal,highlight,shade,deep,glass_hi,glass_mid,glass_dark,off=FAMILIES[f]
 im=Image.new('RGB',(64,64),deep);d=ImageDraw.Draw(im)
 # Symmetric machined housing, bevel lit top-left, dark bottom-right.
 d.polygon([(2,8),(8,2),(55,2),(61,8),(61,55),(55,61),(8,61),(2,55)],fill=metal)
 d.polygon([(2,8),(8,2),(55,2),(59,6),(10,6),(6,10),(6,54),(2,55)],fill=highlight)
 d.polygon([(61,8),(61,55),(55,61),(8,61),(4,57),(53,57),(57,53),(57,9)],fill=shade)
 # Patina is material specific but does not move or flicker between states.
 if f in ('exposed_copper_bulb','weathered_copper_bulb'):
  for x,y in [(10,4),(48,4),(4,12),(57,48),(10,57),(48,57)]:
   d.rectangle((x,y,x+2,y+2),fill=shade)
 # Mounting lugs and rivets read at 16 px.
 for x,y in [(8,8),(55,8),(8,55),(55,55)]:
  d.ellipse((x-3,y-3,x+3,y+3),fill=deep)
  d.rectangle((x-1,y-2,x+1,y+1),fill=highlight)
 # Black recessed optical socket, wide chamfer ring and 4 flat cel facets.
 d.polygon([(18,8),(45,8),(55,18),(55,45),(45,55),(18,55),(8,45),(8,18)],fill=deep)
 d.polygon([(18,11),(45,11),(52,18),(52,45),(45,52),(18,52),(11,45),(11,18)],fill=shade)
 d.polygon([(19,14),(44,14),(49,19),(49,44),(44,49),(19,49),(14,44),(14,19)],fill=metal)
 base=glass_mid if lit else off
 hi=glass_hi if lit else mix(off,highlight,.33)
 shadow=glass_dark if lit else deep
 d.polygon([(20,16),(43,16),(47,20),(47,43),(43,47),(20,47),(16,43),(16,20)],fill=base)
 d.polygon([(20,16),(43,16),(47,20),(38,23),(24,23),(16,31),(16,20)],fill=hi)
 d.polygon([(47,20),(47,43),(43,47),(20,47),(16,43),(27,39),(38,40),(42,34)],fill=shadow)
 # The signal is independent of lamp on/off. Red crystal in centre only while powered.
 d.polygon([(31,23),(40,32),(31,41),(23,32)],fill=deep)
 d.polygon([(31,25),(38,32),(31,39),(25,32)],fill='#d63b43' if powered else shade)
 d.polygon([(31,25),(38,32),(31,32),(25,32)],fill='#ffb08d' if powered else metal)
 d.polygon([(25,32),(31,32),(31,39)],fill='#92283d' if powered else deep)
 if powered:d.rectangle((30,29,32,31),fill='#fff5cf')
 return im
def images():return {path(f,l,p):bulb(f,l,p) for f in FAMILIES for l,p in STATES}
def canonical():
 ims=images();zpath=Path(__file__).with_name('CEL-CIRCUIT-v44-Original.zip')
 if not zpath.exists():return {k:png(v) for k,v in ims.items()}
 with zipfile.ZipFile(zpath) as z:
  assert set(z.namelist())==set(ims) and z.testzip() is None
  data={k:z.read(k) for k in ims}
 for k,v in ims.items():assert Image.open(io.BytesIO(data[k])).convert('RGB').tobytes()==v.tobytes(),k
 return data
def lum(im):
 return sum(.2126*r+.7152*g+.0722*b for r,g,b in im.getdata())/(im.width*im.height)
def optical(im):return im.crop((19,16,44,23))
def structural_checks():
 ims=images();assert len(ims)==len(set(v.tobytes() for v in ims.values()))==16
 on=[]
 for f in FAMILIES:
  dark,signal,lit,both=[bulb(f,*st) for st in STATES]
  # Powered state exclusively changes centre crystal; ignition exclusively optical socket.
  for a,b in [(dark,signal),(lit,both)]:
   assert all(a.getpixel((x,y))==b.getpixel((x,y)) for x in range(64) for y in range(64) if not (23<=x<=40 and 23<=y<=41))
   assert a.getpixel((31,30))!=b.getpixel((31,30))
  for a,b in [(dark,lit),(signal,both)]:
   assert all(a.getpixel((x,y))==b.getpixel((x,y)) for x in range(64) for y in range(64) if x<16 or x>47 or y<16 or y>47)
   assert lum(optical(b))>lum(optical(a))+20
  on.append(lum(optical(lit)))
 assert all(a>b for a,b in zip(on,on[1:])),on
 for k,im in ims.items():
  assert im.size==(64,64) and im.mode=='RGB'
  assert len(set(im.resize((16,16),Image.Resampling.NEAREST).getdata()))>=6
 assert len({im.resize((16,16),Image.Resampling.NEAREST).tobytes() for im in ims.values()})==16
 return on
def preview(pathout):
 im=Image.new('RGB',(1040,940),'#25313d');d=ImageDraw.Draw(im)
 f=ImageFont.truetype('DejaVuSans.ttf',14);big=ImageFont.truetype('DejaVuSans.ttf',26)
 d.text((16,10),'NEKOMC / CEL CIRCUIT v44',font=big,fill='white')
 d.text((16,45),'Four oxidation stages • independent lamp / redstone crystal states • original 64 px',font=f,fill='#c5d3d9')
 for j,lbl in enumerate(('OFF / no signal','OFF / signal','ON / no signal','ON / signal')):
  d.text((186+j*210,77),lbl,font=f,fill='#e8f4f4')
 for i,(fam,c) in enumerate(FAMILIES.items()):
  y=108+i*202;d.text((12,y+65),fam.replace('_copper_bulb','').replace('copper_bulb','copper'),font=f,fill='white')
  for j,st in enumerate(STATES):
   x=175+j*210;d.rounded_rectangle((x,y,x+195,y+187),radius=8,fill='#3a4651')
   v=bulb(fam,*st);im.paste(v.resize((144,144),Image.Resampling.NEAREST),(x+8,y+12))
   im.paste(v.resize((16,16),Image.Resampling.NEAREST).resize((32,32),Image.Resampling.NEAREST),(x+157,y+94))
 im.save(pathout)
def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source.resolve()!=out.resolve()
 if expected_sha:assert digest(source)==expected_sha
 intensities=structural_checks();codes=canonical();repl={};checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist())==12574 and s.testzip() is None
  assert 'CEL AURA v43' in json.loads(s.read('pack.mcmeta'))['pack']['description']
  eff=lambda k:s.read(k) if k in names else n.read(k)
  definitions=[k for k in nn if k.endswith('.json') and 'copper_bulb' in k and k.startswith((P+'models/block/',P+'models/item/',P+'items/',P+'blockstates/'))]
  assert len(definitions)==32,len(definitions)
  for k in definitions:assert json.loads(eff(k))==json.loads(n.read(k)),k
  # Verify entire variant dispatch: 8 native/waxed blockstates, each 4 states; same texture resolves for waxed and nonwaxed.
  for fam in FAMILIES:
   for prefix in ('','waxed_'):
    v=json.loads(eff(P+'blockstates/'+prefix+fam+'.json'))['variants'];assert len(v)==4
    for lit,powered in STATES:
     key='lit='+str(lit).lower()+',powered='+str(powered).lower()
     model=v[key]['model'].split(':',1)[1]
     tex=json.loads(eff(P+'models/'+model+'.json'))['textures']['all']
     assert P+'textures/'+tex.split(':',1)[1]+'.png'==path(fam,lit,powered),key
  for k,data in codes.items():
   assert k in names&nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');ni=Image.open(io.BytesIO(n.read(k))).convert('RGBA');new=Image.open(io.BytesIO(data)).convert('RGBA')
   assert new.size==(ni.width*4,ni.height*4)==(64,64)
   assert set(ni.getchannel('A').tobytes())==set(old.getchannel('A').tobytes())==set(new.getchannel('A').tobytes())=={255},k
   assert new.tobytes()!=old.resize(new.size,Image.Resampling.NEAREST).tobytes(),k
   repl[k]=data;checks.append({'texture':k,'width':64,'height':64,'alpha':'opaque','sha256':hashlib.sha256(data).hexdigest()})
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL CIRCUIT v44 | original copper bulb state artwork'
  repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(preview_path)
 return dict(status='PASS_OFFLINE',copper_bulb_textures=16,native_definitions=32,state_dispatches=32,exact_opaque=16,oxidation_luminance=intensities,changed_entries=17,total_entries=12574,pack_sha256=digest(out),pack_sha1=digest(out,'sha1'),bulbs=checks)
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--client',required=True);p.add_argument('--output',required=True);p.add_argument('--qa',required=True);p.add_argument('--preview');p.add_argument('--expected-sha');a=p.parse_args();q=apply(a.base,a.client,a.output,a.expected_sha,a.preview);Path(a.qa).write_text(json.dumps(q,indent=2));print('PASS',q['pack_sha256'])
if __name__=='__main__':main()
