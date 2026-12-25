"""CEL HARVEST - original seed and crop art; crop ages remain native and bottom anchored."""
from pathlib import Path
import argparse,copy,hashlib,io,json,zipfile,math
from PIL import Image,ImageDraw,ImageFont
P='assets/minecraft/'
ITEMS='wheat_seeds beetroot_seeds melon_seeds pumpkin_seeds torchflower_seeds pitcher_pod wheat cocoa_beans sugar_cane nether_wart poisonous_potato'.split()
HEIGHTS={'wheat':[12,20,28,36,48,60,60,64],'nether_wart':[24,44,56]}
EXCLUDED_V16=set('apple golden_apple bread carrot golden_carrot potato baked_potato beetroot cookie melon_slice pumpkin_pie sweet_berries glow_berries beef cooked_beef porkchop cooked_porkchop'.split())
assert not set(ITEMS)&EXCLUDED_V16
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
class Icon:
 def __init__(self):self.im=Image.new('RGBA',(192,192));self.d=ImageDraw.Draw(self.im)
 def poly(self,pts,col,outline=None,w=1):
  pts=[(round(x*3),round(y*3)) for x,y in pts];self.d.polygon(pts,fill=col)
  if outline:self.d.line(pts+[pts[0]],fill=outline,width=max(1,round(w*3)),joint='curve')
 def line(self,pts,col,w=1):
  self.d.line([(round(x*3),round(y*3)) for x,y in pts],fill=col,width=max(1,round(w*3)),joint='curve')
 def end(self):
  im=self.im.resize((64,64),Image.Resampling.LANCZOS);im.putalpha(im.getchannel('A').point(lambda a:255 if a>=128 else 0));return im
def transform(pts,cx,cy,angle,scale=1):
 a=math.radians(angle);return [(cx+scale*(x*math.cos(a)-y*math.sin(a)),cy+scale*(x*math.sin(a)+y*math.cos(a))) for x,y in pts]
SEEDS={
 'wheat_seeds':(('#384e2d','#587839','#82a54f','#c3d979'),[(-6,4),(-4,-6),(1,-10),(6,-3),(5,5),(0,9)],[(18,20,-30),(39,22,32),(25,42,16),(45,43,-35)]),
 'beetroot_seeds':(('#5b3e31','#916947','#b89260','#edcc8c'),[(-8,1),(-5,-6),(2,-9),(8,-3),(7,5),(0,9),(-7,6)],[(20,19,10),(43,22,-18),(16,44,-30),(37,44,25)]),
 'melon_seeds':(('#3d343d','#5f4b52','#8a6c68','#c1a392'),[(-5,5),(-5,-6),(0,-11),(5,-4),(5,5),(0,10)],[(18,20,-40),(38,19,34),(25,42,24),(46,44,-18)]),
 'pumpkin_seeds':(('#736047','#b3a078','#e2cfa0','#fff0cd'),[(-7,3),(-5,-6),(0,-11),(6,-5),(8,3),(2,10),(-3,9)],[(18,21,-45),(40,21,35),(22,43,12),(45,43,-30)]),
 'torchflower_seeds':(('#582b29','#a74e39','#db7950','#ffbe6f'),[(-5,5),(-6,-4),(-1,-11),(5,-7),(7,2),(4,9)],[(18,20,-28),(40,21,30),(25,43,14),(46,43,-25)]),
 'cocoa_beans':(('#4b2c26','#8b4937','#bb7550','#e4a77b'),[(-10,5),(-10,-5),(-2,-12),(7,-9),(11,-1),(8,8),(1,12),(-7,10)],[(19,22,-31),(43,27,30),(30,45,-8)])}
def seed(i,p,shape,cx,cy,ang,scale=1):
 o,s,b,h=p;pts=transform(shape,cx,cy,ang,scale)
 i.poly(pts,b,o,1.5)
 c=(cx,cy);i.poly([pts[0],pts[1],pts[2],c],h);i.poly([c,pts[2],pts[3],pts[4],pts[-1]],s)
 i.line(pts+[pts[0]],o,1.4);i.line(transform([(-3,-4),(0,-6),(3,-3)],cx,cy,ang,scale),h,1.4)
def seed_item(name):
 i=Icon();p,s,positions=SEEDS[name]
 for x,y,a in positions:seed(i,p,s,x,y,a,1.08 if name=='cocoa_beans' else 1)
 return i.end()
def leaf(i,a,b,p,width=5):
 x,y=a;u,v=b;dx=u-x;dy=v-y;l=max(.01,math.hypot(dx,dy));nx=-dy/l*width;ny=dx/l*width
 mid=(x+dx*.53,y+dy*.53);o,s,h=p
 shape=[a,(mid[0]+nx,mid[1]+ny),b,(mid[0]-nx*.55,mid[1]-ny*.55)]
 i.poly(shape,s,o,1.2);i.poly([a,(mid[0]+nx,mid[1]+ny),b],h);i.line([a,b],o,.65)
def wheat_item():
 i=Icon();stem='#53603a';light='#b1aa62';o='#79552a';gold='#deb760';hl='#f8dc91'
 for x,y,tx,ty in [(24,57,12,17),(31,58,31,9),(38,57,51,17)]:
  i.line([(x,y),((x+tx)/2,(y+ty)/2),(tx,ty)],stem,3);i.line([(x-1,y),(tx,ty)],light,1.3)
  for z in range(4):
   f=z/4;cx=tx+(x-tx)*f*.46;cy=ty+(y-ty)*f*.46
   for dx in (-1,1):
    seed(i,(o,'#b17f3e',gold,hl),[(-4,3),(-4,-3),(0,-6),(4,-3),(4,3),(0,5)],cx+dx*4,cy+2,dx*35,.88)
  seed(i,(o,'#b17f3e',gold,hl),[(-3,3),(-3,-3),(0,-6),(3,-3),(3,3),(0,5)],tx,ty,5,.9)
 leaf(i,(27,50),(11,38),('#53603a','#8e9250','#c3b66b'),4);leaf(i,(36,49),(53,38),('#53603a','#8e9250','#c3b66b'),4)
 i.line([(22,49),(41,47)],'#a0773b',2);return i.end()
def pitcher():
 i=Icon();shape=[(-12,10),(-14,-4),(-9,-16),(1,-19),(11,-13),(16,0),(12,14),(0,20)]
 seed(i,('#4f392e','#82523d','#ba8a57','#edd2a0'),shape,31,33,-22,1.14)
 i.poly([(19,41),(21,26),(28,15),(35,18),(30,29),(30,43)],'#a66e46','#654235',1.4)
 i.line([(25,23),(24,35),(30,44)],'#e5bb83',1.8);return i.end()
def cane():
 i=Icon()
 for x,y,angle in [(22,33,-24),(40,31,17)]:
  sh=transform([(-6,-25),(6,-25),(6,25),(-6,25)],x,y,angle)
  i.poly(sh,'#81b567','#3d6841',2)
  i.poly(transform([(-5,-23),(-1,-23),(-1,23),(-5,23)],x,y,angle),'#bad38c')
  i.poly(transform([(3,-23),(5,-23),(5,23),(3,23)],x,y,angle),'#548558')
  for yy in (-12,3,18):
   i.line(transform([(-5,yy),(5,yy)],x,y,angle),'#3d6841',2)
   i.line(transform([(-4,yy-2),(4,yy-2)],x,y,angle),'#d0e3a8',1)
  i.poly(transform([(-6,-25),(0,-28),(6,-25),(0,-22)],x,y,angle),'#c4dea0','#3d6841',1.4)
 return i.end()
def wart_item():
 i=Icon()
 for x,y,ang,sc in [(16,33,-20,1),(29,19,8,1.1),(43,34,25,1.1),(29,46,8,.95)]:
  seed(i,('#5e2837','#9e334c','#cf5267','#f4908a'),[(-10,4),(-9,-6),(-2,-10),(7,-8),(10,-1),(8,8),(0,11),(-7,9)],x,y,ang,sc)
 return i.end()
def poison():
 i=Icon();shape=[(7,32),(16,19),(31,9),(49,13),(58,29),(53,45),(38,56),(20,53),(10,45)]
 i.poly(shape,'#a5a259','#625d39',2)
 i.poly([(7,32),(16,19),(31,9),(49,13),(37,25),(19,34)],'#d7c47d')
 i.poly([(19,34),(37,25),(57,29),(53,45),(38,56),(20,53)],'#8b8949')
 for pts in [[(16,26),(23,19),(31,21),(29,28),(22,32)],[(39,34),(49,29),(53,38),(46,45),(38,42)],[(24,42),(32,39),(36,47),(29,51)]]:
  i.poly(pts,'#6f9a4f','#526f3c',1);i.line(pts[:3],'#a2bf69',1)
 i.line([(14,35),(17,37)],'#5c6040',2);i.line([(35,16),(38,18)],'#696844',2);return i.end()
def item_art(n):
 if n in SEEDS:return seed_item(n)
 return {'wheat':wheat_item,'pitcher_pod':pitcher,'sugar_cane':cane,'nether_wart':wart_item,'poisonous_potato':poison}[n]()
# Crop textures drawn independently from item art. UV origin top and base row exactly bottom.
def crop_art(kind,stage):
 h=HEIGHTS[kind][stage];im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 top=64-h
 def polygon(pts,fill):d.polygon([(round(x),round(y)) for x,y in pts],fill=fill)
 def line(pts,fill,w=1):d.line([(round(x),round(y)) for x,y in pts],fill=fill,width=w,joint='curve')
 if kind=='wheat':
  mature=stage>=5;stem='#7c8243' if mature else '#4c8543';bright='#c0b875' if mature else '#a7cc70';dark='#536236' if mature else '#335a35'
  for j,x in enumerate((9,22,35,48,57) if stage>=3 else (13,30,47)):
   ht=h if j==1 else max(9,h-(j%3+1)*max(1,h//11));y=64-ht;tx=x+(j%3-1)*min(3,stage+1)
   wd=2 if stage<3 else 3
   polygon([(x-wd,63),(x+wd,63),(tx+wd,y+2),(tx,y),(tx-wd,y+1)],dark)
   line([(x,63),(tx,y+1)],stem,wd);line([(x-1,62),(tx-1,y+2)],bright)
   if stage<5:
    for side in (-1,1):
     yy=64-ht*.35;tip=(max(1,min(62,x+side*(4+stage*1.6))),max(top,yy-ht*.45))
     polygon([(x,yy),(x+side*2,yy-ht*.24),tip,(x+side*5,yy-ht*.10)],stem)
     line([(x,yy),(tip[0],tip[1])],bright)
    if stage>=2:
     polygon([(tx-2,y+5),(tx,y),(tx+3,y+3),(tx+1,y+9)],bright)
   else:
    # Developing heads gradually become honey gold and broaden at the final harvest.
    gold=['#a6b45e','#c3ab59','#dfb85e'][stage-5];hi=['#d0d48a','#ead68a','#f7dc95'][stage-5];shadow=['#667841','#96763d','#9d7136'][stage-5]
    headh=14+(stage-5)*3;headw=4+(stage-5)
    polygon([(tx,y),(tx-headw,y+5),(tx-headw,y+headh-4),(tx,y+headh),(tx+headw,y+headh-4),(tx+headw,y+5)],shadow)
    for k in range(3+(stage==7)):
     yy=y+3+k*4
     polygon([(tx,yy-2),(tx-headw+1,yy),(tx-headw+1,yy+3),(tx,yy+4)],gold)
     polygon([(tx,yy-2),(tx+headw-1,yy),(tx+headw-1,yy+3),(tx,yy+4)],hi)
    line([(tx,y),(tx,y+headh-1)],gold)
    for side in (-1,1):
     yy=64-ht*.37;tip=(max(1,min(62,x+side*8)),max(top,yy-11))
     polygon([(x,yy),(x+side*2,yy-7),tip,(x+side*6,yy-2)],stem)
 elif kind=='nether_wart':
  # Red lobed fungal heads sprout from short burgundy branches; all roots grounded.
  for j,x in enumerate((12,31,49) if stage==0 else (7,19,32,45,57)):
   ht=h if j==1 else max(12,h-(j%3+1)*max(2,h//9));y=64-ht
   stem=['#75424a','#773340','#8c3549'][stage];o='#532935';mid=['#a74755','#c14c62','#d2536d'][stage];hi=['#d87a77','#f08c89','#f7988f'][stage]
   line([(x,63),(x,y+8)],o,4+stage*2);line([(x-1,62),(x-1,y+8)],stem,2)
   w=6+stage*2;hh=9+stage*4
   polygon([(x,y),(max(0,x-w),y+4),(max(0,x-w),y+hh-3),(x,y+hh),(min(63,x+w),y+hh-3),(min(63,x+w),y+4)],o)
   polygon([(x,y+1),(max(1,x-w+1),y+5),(max(1,x-w+1),y+hh-4),(x,y+hh-1),(min(62,x+w-1),y+hh-4),(min(62,x+w-1),y+5)],mid)
   polygon([(x,y+1),(max(1,x-w+1),y+5),(x-1,y+8),(min(62,x+w-1),y+5)],hi)
   if stage>=1:
    for side in (-1,1):
     yy=64-ht*.32;xx=max(3,min(60,x+side*(5+stage*2)))
     line([(x,yy),(xx,yy-7)],stem,4);polygon([(xx,yy-11),(xx-4,yy-7),(xx-3,yy-2),(xx+4,yy-3),(xx+4,yy-8)],mid);line([(xx-2,yy-8),(xx+2,yy-8)],hi)
 # Never emit above the native age height, any stray pixels are excluded.
 if top:d.rectangle((0,0,63,top-1),fill=(0,0,0,0))
 return im
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def art():
 return {**{P+'textures/item/'+n+'.png':item_art(n) for n in ITEMS},**{P+'textures/block/'+kind+'_stage'+str(j)+'.png':crop_art(kind,j) for kind,hs in HEIGHTS.items() for j in range(len(hs))}}
def preview_art(images,path):
 cols=5;cw=196;ch=145;rows=(len(images)+cols-1)//cols
 sheet=Image.new('RGB',(cols*cw,rows*ch+40),'#263440');d=ImageDraw.Draw(sheet)
 try:font=ImageFont.truetype('DejaVuSans.ttf',14);title=ImageFont.truetype('DejaVuSans.ttf',22)
 except OSError:font=ImageFont.load_default();title=font
 d.text((14,10),'NEKOMC / CEL HARVEST v29 - seeds, farm items and crop stages',font=title,fill='white')
 for j,(k,im) in enumerate(images.items()):
  x=(j%cols)*cw+4;y=(j//cols)*ch+40;d.rounded_rectangle((x,y,x+cw-8,y+ch-8),6,fill='#435161')
  for u,c in enumerate(('#f0eadb','#142331')):
   xx=x+8+u*72;d.rectangle((xx,y+7,xx+64,y+71),fill=c);sheet.paste(im,(xx,y+7),im)
  small=im.resize((16,16),Image.Resampling.LANCZOS);sheet.paste(small,(x+159,y+80),small)
  d.text((x+8,y+91),Path(k).stem.replace('_',' '),font=font,fill='white')
 sheet.save(path)
def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha
 images=art();assert len(images)==22 and len({png(im) for im in images.values()})==22
 overlay={k:png(im) for k,im in images.items()};checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as nat:
  names=set(s.namelist());nn=set(nat.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  def effective(k):return json.loads(s.read(k) if k in names else nat.read(k))
  crop=effective(P+'models/block/crop.json');assert len(crop['elements'])==4
  for e in crop['elements']:
   assert e['from'][1]==-1 and e['to'][1]==15
   for f in e['faces'].values():assert f['texture']=='#crop' and f.get('tintindex',-1)==-1 and set(f['uv'])=={0,16}
  for kind,hs in HEIGHTS.items():
   state=effective(P+'blockstates/'+kind+'.json')['variants'];sequence=[state['age='+str(j)]['model'].rsplit('/',1)[1] for j in range(len(state))]
   expected=[kind+'_stage'+str(j) for j in ([0,1,1,2] if kind=='nether_wart' else range(8))];assert sequence==expected
  for k,im in images.items():
   assert k in names and k in nn and k+'.mcmeta' not in names|nn
   old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');orig=Image.open(io.BytesIO(nat.read(k))).convert('RGBA');n=Path(k).stem
   a=im.getchannel('A');bb=a.getbbox();opaque=sum(v==255 for v in a.getdata())
   assert im.size==(64,64) and set(a.getdata())=={0,255} and overlay[k]!=s.read(k) and overlay[k]!=nat.read(k)
   if '/item/' in k:
    m=effective(P+'models/item/'+n+'.json');it=effective(P+'items/'+n+'.json')
    assert m=={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/'+n}} and it=={'model':{'type':'minecraft:model','model':'minecraft:item/'+n}}
    assert bb[0]>=3 and bb[1]>=3 and bb[2]<=61 and bb[3]<=62 and opaque>400
    assert old.size==(32,32) and orig.size==(16,16)
    detail={'model':'item/generated','item_margins':True,'tint':False}
   else:
    kind,stage=n.rsplit('_stage',1);stage=int(stage);height=HEIGHTS[kind][stage]
    assert effective(P+'models/block/'+n+'.json')=={'parent':'minecraft:block/crop','textures':{'crop':'minecraft:block/'+n}}
    assert bb[1]==64-height and bb[3]==64 and old.getchannel('A').getbbox()[1]==bb[1]
    assert old.size==(64,64) and orig.size==(16,16)
    detail={'model':'block/crop','age_texture':stage,'height_px':height,'native_height_preserved':True,'rooted_at_bottom':True,'native_uv_full':True,'tint':False}
   checks.append({'name':k,'size':[64,64],'alpha_binary':True,'opaque_pixels':opaque,'bbox':bb,'sha256':hashlib.sha256(overlay[k]).hexdigest(),**detail})
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL HARVEST v29 | 22 original farming sprites and cumulative CEL ARCHITECTURE';repl=overlay|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl.get(info.filename) if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:
   assert z.testzip() is None and set(z.namelist())==names
   assert {n for n in names if z.read(n)!=s.read(n)}==set(repl)
   assert all(z.read(n)==v for n,v in repl.items())
 if preview:preview_art(images,preview)
 return {'status':'PASS_OFFLINE','version':29,'harvest_textures':22,'item_icons':11,'crop_stages':11,'preserved_native_crop_age_map':True,'preserved_native_crop_height':11,'binary_alpha':22,'crop_art_new_alpha_mask':True,'native_uv_preserved':True,'native_tint_preserved':True,'native_models_changed':0,'blockstates_changed':0,'atlas_changed':0,'total_entries':len(names),'changed_entries':23,'other_entries_unchanged':len(names)-23,'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);a=p.parse_args()
 q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}))
