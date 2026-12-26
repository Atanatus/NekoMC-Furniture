"""CEL WAX — original cel-painted candles. Native UV topology, blockstate/particles and cake geometry untouched."""
import argparse,copy,hashlib,io,json,zipfile,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageColor,ImageFont
if not __debug__: raise RuntimeError('QA assertions required')
P='assets/minecraft/'
# Base, deep shadow, edge, soft highlight (authored palette), distinctive wax flow offsets.
S={
'candle':('#e9c28d','#996344','#c98e58','#fff0bc',0),
'white':('#e5e3db','#a4a8aa','#bfc4c1','#ffffff',1),
'light_gray':('#b1b8b8','#6d7980','#89999d','#e3ebeb',2),
'gray':('#5c6874','#303743','#454f5e','#9baab8',3),
'black':('#353443','#1a1927','#282739','#706b83',4),
'brown':('#946a54','#553a36','#775245','#d6a887',5),
'red':('#b5474a','#702337','#953244','#f58b83',6),
'orange':('#dc8342','#8d4733','#b85e36','#ffbd6d',7),
'yellow':('#e4bd4e','#9e7934','#bc932f','#fff4a8',8),
'lime':('#9bbc52','#536e32','#769738','#d9f097',9),
'green':('#638448','#304a36','#47653b','#b0d17a',10),
'cyan':('#3f8f95','#21535f','#2b6f78','#9cd9d6',11),
'light_blue':('#7cb0d5','#426c9c','#578bb7','#c8ebf9',12),
'blue':('#4b66a8','#283762','#354c88','#a0b7f4',13),
'purple':('#7950a1','#442b64','#5d3b86','#c9ace8',14),
'magenta':('#bd5d9f','#743562','#99487f','#f4b0d9',15),
'pink':('#e6a3b8','#995b78','#c37897','#fff0de',16)}
def stem(n):return n if n=='candle' else n+'_candle'
def digest(p,alg='sha256'):return hashlib.new(alg,Path(p).read_bytes()).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def rgb(c):return ImageColor.getrgb(c)
def blend(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a) if isinstance(a,str) else a,rgb(b) if isinstance(b,str) else b))
def wax(name,lit=False):
 base,shadow,edge,hi,phase=S[name];im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 # UV faces are narrow 2x2/2x6 units. All sampled texels inside the native UV rectangles are opaque.
 d.rectangle((0,20,3,23),fill='#302a35');d.line((1,20,1,22),fill='#6f5c56')
 d.rectangle((0,24,7,31),fill=edge);d.rectangle((1,25,6,30),fill=base)
 d.polygon([(1,25),(5,25),(6,26),(5,27),(2,27),(1,29)],fill=hi)
 d.rectangle((3,27,4,28),fill=shadow)
 d.rectangle((0,32,7,55),fill=base);d.rectangle((0,32,1,55),fill=shadow);d.rectangle((6,32,7,55),fill=edge)
 d.polygon([(2,32),(5,32),(6,36),(5,39+phase%3),(4,36+phase%3),(3,37),(2,42-phase%4)],fill=hi)
 d.line((2,45,2,49),fill=blend(base,hi,.55));d.polygon([(2,52),(4,51),(7,52),(7,55),(2,55)],fill=edge)
 d.rectangle((0,56,7,63),fill=shadow);d.rectangle((1,57,6,62),fill=edge)
 if lit:
  # Light appears only in crown/wick/first part of wax; native particle owns actual flame.
  for y in range(24,43):
   t=.68 if y<=31 else .54 if y<=35 else .27 if y<=39 else .12
   for x in range(8):
    p=im.getpixel((x,y));im.putpixel((x,y),blend(p[:3],'#ffe19a',t)+(255,))
  d.point((1,20),fill='#ffb15a')
 return im
def icon(name):
 base,shadow,edge,hi,phase=S[name];im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 # Independent illustrated icon: wax silhouette and small dark wick, no flame on unlit inventory icon.
 left=20+phase%2;right=46-(phase//2)%2;mid=33;top=14+phase%3
 d.line([(33,13),(32,8),(33,4)],fill='#2d2932',width=3)
 d.polygon([(left+3,top),(mid-3,top-3),(right-3,top-1),(right,top+5),(right,55),(right-4,61),(left+4,62),(left,57),(left,top+7)],fill=shadow)
 d.polygon([(left+3,top+5),(mid-3,top+2),(right-4,top+4),(right-3,56),(right-7,59),(left+5,59),(left+3,55)],fill=base)
 d.polygon([(left+4,top+5),(mid-1,top+6),(mid-2,top+18+phase%4),(mid-5,top+22),(mid-8,top+14),(left+4,top+12)],fill=hi)
 d.polygon([(right-5,top+6),(right-3,top+6),(right-3,55),(right-7,58),(right-8,top+17)],fill=edge)
 d.ellipse((left+3,top-2,right-3,top+7),fill=hi,outline=edge,width=2)
 d.ellipse((30,top+1,36,top+4),fill=shadow);d.line([(33,top+1),(32,8),(33,4)],fill='#332d35',width=3)
 d.line((left+5,top+24,left+5,50),fill=blend(base,hi,.65),width=2)
 d.line((left+7,56,right-7,56),fill=edge,width=2)
 return im
def canonical():
 ims={}
 for n in S:
  for lit in (False,True):ims[P+'textures/block/'+stem(n)+('_lit' if lit else '')+'.png']=wax(n,lit)
  ims[P+'textures/item/'+stem(n)+'.png']=icon(n)
 zpath=Path(__file__).with_name('CEL-WAX-v42-Original.zip')
 if not zpath.exists():return {k:png(i) for k,i in ims.items()}
 with zipfile.ZipFile(zpath) as z:
  assert set(z.namelist())==set(ims) and z.testzip() is None
  data={k:z.read(k) for k in ims}
 for k,im in ims.items():assert Image.open(io.BytesIO(data[k])).convert('RGBA').tobytes()==im.tobytes(),k
 return data
def check_pair(name):
 off,on=wax(name),wax(name,True)
 assert off.getchannel('A').tobytes()==on.getchannel('A').tobytes()
 assert off.crop((0,43,8,64)).tobytes()==on.crop((0,43,8,64)).tobytes()
 assert off.crop((0,24,8,32)).tobytes()!=on.crop((0,24,8,32)).tobytes()
 assert all(off.getpixel((x,y))[3]==(255 if (0<=x<8 and 24<=y<64) or (0<=x<4 and 20<=y<24) else 0) for y in range(64) for x in range(64))
 i=icon(name); assert i.getchannel('A').getbbox()[0]>=20 and i.getchannel('A').getbbox()[2]<=48 and i.getchannel('A').getbbox()[1]>=3 and i.getchannel('A').getbbox()[3]<=64
 assert set(i.getchannel('A').tobytes())=={0,255}
 small=i.resize((16,16),Image.Resampling.NEAREST); assert len(set(small.getdata()))>=6 and small.getchannel('A').getbbox()[3]>=14
 return True
def preview(path):
 im=Image.new('RGB',(1080,780),'#26313b');d=ImageDraw.Draw(im);font=ImageFont.truetype('DejaVuSans.ttf',14);big=ImageFont.truetype('DejaVuSans.ttf',25)
 d.text((16,10),'NEKOMC / CEL WAX v42 — original candle family',font=big,fill='white');d.text((16,43),'Item • unlit wax • lit crown • 16px item sample (no simulated flame)',font=font,fill='#becbd4')
 for j,n in enumerate(S):
  x=10+j%5*214;y=74+j//5*172;d.rounded_rectangle((x,y,x+205,y+162),7,fill='#3d4953');d.text((x+8,y+7),n.replace('_',' '),font=font,fill='white')
  a=icon(n);small=a.resize((16,16),Image.Resampling.NEAREST);im.paste(a,(x+4,y+29),a);im.paste(small.resize((40,40),Image.Resampling.NEAREST),(x+18,y+100),small.resize((40,40),Image.Resampling.NEAREST))
  for k,lit in enumerate((False,True)):
   w=wax(n,lit);side=w.crop((0,32,8,56)).resize((28,84),Image.Resampling.NEAREST);top=w.crop((0,24,8,32)).resize((28,28),Image.Resampling.NEAREST);wick=w.crop((0,20,4,24)).resize((14,14),Image.Resampling.NEAREST)
   xx=x+85+k*54;im.paste(side,(xx,y+60),side);im.paste(top,(xx,y+32),top);im.paste(wick,(xx+7,y+16),wick)
 im.save(path)
def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source.resolve()!=out.resolve()
 if expected_sha:assert digest(source)==expected_sha
 codes=canonical();repl={};checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist())==12574 and s.testzip() is None
  assert 'CEL FAIENCE v41' in json.loads(s.read('pack.mcmeta'))['pack']['description']
  eff=lambda k:s.read(k) if k in names else n.read(k)
  definitions=[k for k in nn if k.endswith('.json') and 'candle' in k and k.startswith((P+'models/block/',P+'models/item/',P+'items/',P+'blockstates/'))]
  assert len(definitions)==243,len(definitions)
  for k in definitions:assert json.loads(eff(k))==json.loads(n.read(k)),k
  for name in S:
   check_pair(name)
   for what in ('block','block_lit','item'):
    lit=what=='block_lit';folder='item' if what=='item' else 'block';k=P+'textures/'+folder+'/'+stem(name)+('_lit' if lit else '')+'.png'
    assert k in names&nn and k+'.mcmeta' not in names|nn
    old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');ni=Image.open(io.BytesIO(n.read(k))).convert('RGBA');new=Image.open(io.BytesIO(codes[k])).convert('RGBA');assert ni.size==(16,16) and new.size==(64,64)
    if folder=='block':
     assert new.getchannel('A').tobytes()==ni.getchannel('A').resize((64,64),Image.Resampling.NEAREST).tobytes()==old.getchannel('A').tobytes(),k
    else:assert new.getchannel('A').getbbox()[0]>=20 and new.getchannel('A').getbbox()[2]<=48 and set(new.getchannel('A').tobytes())=={0,255},k
    assert new.tobytes()!=old.resize((64,64),Image.Resampling.NEAREST).tobytes(),k
    repl[k]=codes[k];checks.append({'texture':k,'size':64,'block_alpha_exact':folder=='block','sha256':hashlib.sha256(codes[k]).hexdigest()})
  assert len({hashlib.sha256(b).hexdigest() for b in repl.values()})==51
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL WAX v42 | original wax candle artwork'
  repl['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(preview_path)
 return dict(status="PASS_OFFLINE",candle_textures=51,candle_families=17,exact_block_alpha=34,native_definitions=len(definitions),changed_entries=52,total_entries=12574,pack_sha256=digest(out),pack_sha1=digest(out,'sha1'),candles=checks)
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--client',required=True);p.add_argument('--output',required=True);p.add_argument('--qa',required=True);p.add_argument('--preview');p.add_argument('--expected-sha');a=p.parse_args();q=apply(a.base,a.client,a.output,a.expected_sha,a.preview);Path(a.qa).write_text(json.dumps(q,indent=2));print('PASS',q['pack_sha256'])
if __name__=='__main__':main()
