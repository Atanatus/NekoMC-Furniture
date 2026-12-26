"""CEL LUMEN v34. Original painted torch and lantern family, fixed native UV/alpha and animation."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,hashlib,io,json,zipfile,copy,collections
if not __debug__:raise RuntimeError('QA assertions required; do not run optimized Python')
P='assets/minecraft/'
PALETTES={
 'warm':('#302b35','#625047','#99704c','#d4b481','#82442f','#e27739','#ffc561','#fff5c3'),
 'soul':('#273241','#42586a','#648d98','#b4d7d4','#244a6a','#2e9ba8','#77e4df','#e3ffff'),
 'redstone':('#392e40','#6c4250','#a56a61','#d8af98','#742a41','#c94455','#ff8a84','#ffded2'),
 'off':('#2e2c34','#584a4b','#8e6e5f','#b1a08c','#3c333a','#605451','#81736d','#a99a88')}

def rect(d,a,c):d.rectangle(a,fill=c)
def scaled_mask(rows):
 m=Image.new('L',(16,len(rows)));m.putdata([255 if x=='#' else 0 for row in rows for x in row]);return m.resize((64,4*len(rows)),Image.Resampling.NEAREST)
TORCH_MASK=['................']*6+['.......##.......']*10
RED_MASK=['................']*5+['......####......']*4+['.......##.......']*7
LANTERN_MASK=['.####...........','.####......###..','######.....#.#..','######.....#.#..','######.....###..','######..........','######.....#.#..','######.....###..','######..........','######..........','######.....###..','######.....#.#..','######..........','######..........','######..........','................']
ITEM_MASK=['................','........#.......','.......##.......','.......##.......','.......#........','......####......','......####......']+['.....######.....']*7+['................']*2

def torch(kind):
 ink,shade,mid,hi,deep,light,bright,core=PALETTES[kind];im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 # Two-unit model shaft, graphic lacquered wood, narrow cut edge and angled bevel.
 rect(d,(28,24,35,63),ink);rect(d,(29,27,34,62),shade);rect(d,(29,28,32,62),mid)
 d.polygon([(29,38),(33,35),(33,40),(29,43)],fill=hi);d.polygon([(29,50),(33,47),(33,52),(29,55)],fill=hi)
 rect(d,(28,34,35,36),ink);rect(d,(29,34,34,34),hi);rect(d,(28,58,35,60),ink);rect(d,(29,58,33,58),mid)
 # Native model supplies particles; only the ember cap is painted, not a fake flame.
 rect(d,(28,24,35,31),deep);rect(d,(29,25,34,29),light);d.polygon([(29,25),(33,25),(34,27),(31,29),(29,28)],fill=bright);rect(d,(30,25,32,26),core)
 if kind=='redstone':
  rect(d,(24,20,39,35),deep);d.polygon([(24,20),(27,16),(35,16),(39,20),(38,28),(34,31),(27,29)],fill=light);d.polygon([(27,18),(33,17),(36,20),(34,24),(27,23)],fill=bright);rect(d,(28,18,31,20),core);d.line([(24,29),(29,26),(35,28),(39,26)],fill=deep,width=2)
 im.putalpha(scaled_mask(RED_MASK if kind=='redstone' else TORCH_MASK));return im

def lantern_frame(kind,frame):
 ink,shade,mid,hi,deep,light,bright,core=PALETTES[kind];im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 # Exactly the 6x7 face UV (0,2)-(6,9), top cap and separate underside.
 rect(d,(0,0,23,59),ink)
 rect(d,(4,0,19,7),shade);rect(d,(5,0,18,2),hi);rect(d,(6,3,17,6),mid)
 rect(d,(0,8,23,10),mid);rect(d,(1,8,18,9),hi);rect(d,(2,11,21,32),shade)
 rect(d,(4,12,19,30),deep);rect(d,(5,13,18,29),light)
 d.polygon([(5,13),(15,13),(18,16),(18,27),(12,30),(5,26)],fill=bright)
 # Three animation frames: central panel cycles subtly, all metal/chain pixels fixed.
 c=(7,8,9)[frame];d.polygon([(c,15),(c+5,14),(c+7,17),(c+6,25),(c+2,28),(c,25)],fill=core)
 d.polygon([(15,15),(18,17),(18,29),(13,29),(16,25)],fill=light)
 d.line([(6,15),(6,25),(10,28)],fill=hi,width=1)
 rect(d,(0,11,3,32),mid);rect(d,(0,12,1,29),hi);rect(d,(20,11,23,32),ink);rect(d,(20,13,21,29),mid)
 rect(d,(0,33,23,35),ink);rect(d,(1,33,19,33),hi);rect(d,(2,34,20,34),mid)
 # Bottom / top UV: layered metal inset, no glow animation here.
 rect(d,(0,36,23,59),ink);rect(d,(2,38,21,57),shade);rect(d,(4,40,19,55),mid);rect(d,(6,42,17,53),shade);d.line([(3,55),(3,39),(19,39)],fill=hi,width=2);d.line([(20,40),(20,56),(5,56)],fill=ink,width=2)
 # Handle atlas logical mask authored from UV geometry, never resampled vanilla RGB.
 rect(d,(44,4,55,51),ink);d.line([(45,5),(54,5),(54,19),(45,19),(45,25),(54,25),(54,29)],fill=mid,width=2);d.line([(45,41),(54,41),(54,51)],fill=hi,width=2)
 im.putalpha(scaled_mask(LANTERN_MASK));return im

def lantern(kind):
 im=Image.new('RGBA',(64,192))
 for n in range(3):im.paste(lantern_frame(kind,n),(0,64*n))
 return im

def item(kind):
 ink,shade,mid,hi,deep,light,bright,core=PALETTES[kind];im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 rect(d,(28,4,35,19),ink);d.line([(33,5),(30,9),(30,17)],fill=hi,width=2)
 rect(d,(24,20,39,27),shade);rect(d,(25,20,38,22),hi);rect(d,(26,24,37,27),mid)
 rect(d,(20,28,43,55),ink);rect(d,(22,30,40,52),shade);rect(d,(24,31,38,50),deep);rect(d,(25,32,37,49),light)
 d.polygon([(25,32),(34,31),(37,35),(36,46),(30,49),(25,46)],fill=bright)
 d.polygon([(28,34),(33,33),(35,36),(32,44),(28,46),(27,41)],fill=core)
 rect(d,(20,30,22,51),mid);rect(d,(20,31,20,49),hi);rect(d,(39,29,42,52),ink);rect(d,(39,32,40,50),mid)
 rect(d,(20,52,43,55),ink);rect(d,(21,52,40,53),hi);rect(d,(22,54,39,54),mid)
 im.putalpha(scaled_mask(ITEM_MASK));return im

def renders():
 return {P+'textures/block/'+n+'.png':torch(k) for n,k in [('torch','warm'),('soul_torch','soul'),('redstone_torch','redstone'),('redstone_torch_off','off')]} | {P+'textures/'+t+'/'+n+'.png':(lantern(k) if t=='block' else item(k)) for n,k in [('lantern','warm'),('soul_lantern','soul')] for t in ('block','item')}

def png(i):
 b=io.BytesIO();i.save(b,format='PNG',optimize=True);return b.getvalue()
def digest(p,alg='sha256'):
 h=hashlib.new(alg)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def overlay(images):
 codes={k:png(i) for k,i in images.items()};canonical=Path(__file__).with_name('CEL-LUMEN-v34-Original-Textures.zip')
 if canonical.is_file():
  with zipfile.ZipFile(canonical) as z:assert z.testzip() is None and set(z.namelist())==set(codes);codes={k:z.read(k) for k in codes}
  for k,i in images.items():assert Image.open(io.BytesIO(codes[k])).convert('RGBA').tobytes()==i.tobytes(),k
 return codes

def preview(images,path):
 p=Image.new('RGB',(960,520),'#263440');d=ImageDraw.Draw(p)
 try:font=ImageFont.truetype('DejaVuSans.ttf',22)
 except OSError:font=ImageFont.load_default()
 d.text((20,13),'NEKOMC / CEL LUMEN v34 — native lighting artwork',fill='white',font=font)
 for j,(k,i) in enumerate(images.items()):
  x=j%4*240+8;y=j//4*230+48;d.rounded_rectangle((x,y,x+224,y+215),8,fill='#435161');d.text((x+8,y+7),k.split('/')[-2]+' / '+Path(k).stem,fill='white')
  frame=i.crop((0,0,64,64));
  if i.height==192:
   # Show actual sampled side and underside UV, not pretend a complete 3D render.
   side=frame.crop((0,8,24,36)).resize((84,98),Image.Resampling.NEAREST);p.paste(side,(x+8,y+34),side);p.paste(frame,(x+112,y+40),frame)
   d.text((x+6,y+140),'UV side / atlas; 3 frames',fill='white')
   for f in range(3):
    s=i.crop((0,64*f+8,24,64*f+36));p.paste(s,(x+8+32*f,y+164),s)
  else:
   for m,c in enumerate(('#d9d4c2','#162632')):
    xx=x+8+m*104;d.rectangle((xx,y+34,xx+94,y+128),fill=c);s=frame.resize((94,94),Image.Resampling.NEAREST);p.paste(s,(xx,y+34),s)
   s=frame.resize((16,16),Image.Resampling.NEAREST);p.paste(s,(x+10,y+152),s);d.text((x+33,y+152),'16 px / original UV',fill='white')
 p.save(path)

def apply(source,native,out,expected_sha=None,preview_path=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and out.resolve()!=source.resolve()
 if expected_sha:assert digest(source)==expected_sha.lower()
 images=renders();codes=overlay(images);checks=[]
 with zipfile.ZipFile(source) as s,zipfile.ZipFile(native) as n:
  names=set(s.namelist());nn=set(n.namelist());assert len(names)==len(s.namelist()) and s.testzip() is None
  def eff(k):return s.read(k) if k in names else n.read(k)
  # Refuse shared custom model material changes: family must remain exclusively native.
  refs=[];targets={k.removeprefix(P+'textures/').removesuffix('.png') for k in codes}
  for k in names:
   if k.startswith('assets/nekomc/models/') and k.endswith('.json'):
    for t in json.loads(s.read(k)).get('textures',{}).values():
     if isinstance(t,str) and t.removeprefix('minecraft:') in targets:refs.append((k,t))
  assert not refs,refs
  for k,i in images.items():
   assert k in names&nn;orig=Image.open(io.BytesIO(n.read(k))).convert('RGBA');old=Image.open(io.BytesIO(s.read(k))).convert('RGBA');assert i.size==(orig.width*4,orig.height*4)
   assert i.getchannel('A').tobytes()==orig.getchannel('A').resize(i.size,Image.Resampling.NEAREST).tobytes(),k
   assert set(i.getchannel('A').tobytes())=={0,255} and codes[k]!=s.read(k) and codes[k]!=n.read(k)
   animated=i.height==192;mk=k+'.mcmeta';assert (mk in nn)==animated
   if animated:
    assert json.loads(eff(mk))==json.loads(n.read(mk))=={'animation':{'frametime':8}}
    assert len({i.crop((0,64*f,64,64*(f+1))).tobytes() for f in range(3)})==3
    for f in (1,2):
     # Only glass face center may vary; all metal and every hanging-chain UV is static.
     base=i.crop((0,0,64,64));fr=i.crop((0,64*f,64*(1),64*(f+1)))
     for y in range(64):
      for x in range(64):
       if not (4<=x<=19 and 12<=y<=30):assert base.getpixel((x,y))==fr.getpixel((x,y)),k
   checks.append({'name':k,'size':i.size,'prior_size':old.size,'native_size':orig.size,'exact_logical_alpha':True,'frames':3 if animated else 1,'sha256':hashlib.sha256(codes[k]).hexdigest()})
  relevant=('torch','wall_torch','soul_torch','soul_wall_torch','redstone_torch','redstone_wall_torch','redstone_torch_off','redstone_wall_torch_off','lantern','lantern_hanging','soul_lantern','soul_lantern_hanging','template_torch','template_torch_wall','template_torch_unlit','template_torch_wall_unlit','template_redstone_torch','template_redstone_torch_wall','template_lantern','template_hanging_lantern')
  models=[]
  for name in relevant:
   k=P+'models/block/'+name+'.json';assert k in nn and json.loads(eff(k))==json.loads(n.read(k)),k;models.append(k)
  for name in ('torch','soul_torch','redstone_torch','lantern','soul_lantern'):
   for k in (P+'models/item/'+name+'.json',P+'items/'+name+'.json',P+'blockstates/'+name+'.json'):
    assert k in nn and json.loads(eff(k))==json.loads(n.read(k)),k;models.append(k)
  for name in ('wall_torch','soul_wall_torch','redstone_wall_torch'):
   k=P+'blockstates/'+name+'.json';assert json.loads(eff(k))==json.loads(n.read(k));models.append(k)
  meta=json.loads(s.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL LUMEN v34 | original torch and lantern lighting art';repl=codes|{'pack.mcmeta':json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()}
  with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
   for info in s.infolist():z.writestr(copy.copy(info),repl[info.filename] if info.filename in repl else s.read(info.filename))
  with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==names and {k for k in names if z.read(k)!=s.read(k)}==set(repl)
 if preview_path:preview(images,preview_path)
 return {'status':'PASS_OFFLINE','version':34,'textures':len(codes),'animated':2,'native_model_item_blockstate_checks':len(models),'native_models_changed':0,'physical_lighting_changes':0,'custom_model_texture_references':0,'total_entries':len(names),'changed_entries':len(repl),'other_entries_unchanged':len(names)-len(repl),'world_changes':0,'source_sha256':digest(source),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'runtime_validation':'pending Minecraft; UV preview is not a render certification','checks':checks}
def canonical(path):
 codes=overlay(renders())
 with zipfile.ZipFile(path,'x') as z:
  for k,b in sorted(codes.items()):
   i=zipfile.ZipInfo(k,(2026,12,26,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);p.add_argument('--overlay',type=Path);a=p.parse_args();q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}));
 if a.overlay:canonical(a.overlay)
