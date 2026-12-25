#!/usr/bin/env python3
"""NekoMC Urban Wardrobe v01. Original equipment UV artwork; no player skin or native files used."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, io, zipfile, hashlib, argparse, re
S=4
SETS={
 'bruma':('Bruma','Tech bomber / cargo', '#374c62','#223346','#709cb2','#36d6ce','#303e50','#50657a','#e0e9e9'),
 'solar':('Solar','Varsity / denim', '#cc6b3b','#88402b','#f4be82','#f4e4cb','#384658','#596b83','#e5d6be'),
 'duna':('Duna','Sobrecamisa / cargo', '#c4ae80','#826a49','#f1d8a2','#526f63','#4e6354','#708676','#e6e2cb'),
 'violeta':('Violeta','Hoodie / jogger', '#966fcd','#604594','#c9a9f3','#f4dfbb','#394050','#535f76','#dee1f7'),
 'noche':('Noche','Chaqueta utilitaria / recto', '#2d333b','#151d26','#5e7181','#d6ae5b','#515b68','#677686','#d8e6e6'),
 'puerto':('Puerto','Varsity / chino', '#387f9e','#21566c','#8bc7d7','#fcdfbb','#9b825c','#c9ac78','#e6e7dc'),
}
# Cube unwraps per the standard 64x32 humanoid eq texture. All extents half-open.
def box(u,v,w,d,h):
 return {'top':(u+d,v,w,d),'bottom':(u+d+w,v,w,d),
 'right':(u,v+d,d,h),'front':(u+d,v+d,w,h),
 'left':(u+d+w,v+d,d,h),'back':(u+2*d+w,v+d,w,h)}
BODY=box(16,16,8,4,12)
ARM=box(40,16,4,4,12)
LEG=box(0,16,4,4,12)
UV={'chest':(BODY,ARM),'legs':(BODY,LEG),'feet':(LEG,)}
SLOTS={'chest':'humanoid','legs':'humanoid_leggings','feet':'humanoid'}
def p(hexcolor): return tuple(int(hexcolor[i:i+2],16) for i in (1,3,5))+(255,)
def shade(c,k):return '#'+''.join(f'{max(0,min(255,round(int(c[i:i+2],16)*k))):02x}' for i in (1,3,5))
def png(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def face(face_w,face_h,base):
 return Image.new('RGBA',(face_w*S,face_h*S),p(base))
def rect(d,x0,y0,x1,y1,color): # local pixel natural coords
 if x1>x0 and y1>y0:d.rectangle((round(x0*S),round(y0*S),max(round(x0*S),round(x1*S)-1),max(round(y0*S),round(y1*S)-1)),fill=color)
def poly(d,pts,color):d.polygon([(round(x*S),round(y*S)) for x,y in pts],fill=color)
def line(d,pts,color,w=.25):d.line([(round(x*S),round(y*S)) for x,y in pts],fill=color,width=max(1,round(w*S)))
def make_texture(id,slot):
 label,desc,base,dark,hi,accent,pants,pants_hi,shoe=SETS[id]
 im=Image.new('RGBA',(64*S,32*S))
 for group in UV[slot]:
  for side,(u,v,w,h) in group.items():
   if slot=='chest':
    color=base if side=='front' else dark if side=='right' else shade(base,.84) if side in ('back','left','bottom') else hi
    f=face(w,h,color);d=ImageDraw.Draw(f)
    if side in ('top','bottom'):
     # shoulder seam (neck opening is transparent on the body top)
     rect(d,0,0,w,.5,shade(base,.7))
     if group==BODY and side=='top':
      rect(d,2.25,1.1,w-2.25,2.85,(0,0,0,0))
    else:
     # structured cel planes, folds, ribbed hem
     poly(d,[(0,0),(w*.38,0),(w*.31,h*.56),(0,h*.76)],hi if side=='front' else shade(color,1.12))
     poly(d,[(w,h*.20),(w*.61,h*.5),(w*.81,h*.85),(w,h)],dark)
     rect(d,0,h-1.0,w,h,dark)
     line(d,[(0,h-1),(w,h-1)],accent,.25)
     if group==ARM:
      # cuffs and thin panel stripes; keep final .75 rows transparent for skin/shirt cuffs
      rect(d,0,0,w,1.5,dark)
      if id in ('solar','puerto'):rect(d,.6,1.75,w-.6,8.75,accent)
      elif id=='noche':rect(d,.75,2,w-.75,2.55,accent)
      else:
       line(d,[(.7,2),(.85,8.75)],accent,.35)
      rect(d,0,10.8,w,h,(0,0,0,0))
     elif side=='front':
      # collar, center closure, pockets. Each look has a unique geometry of accent panels.
      poly(d,[(1.4,0),(3.8,2.1),(6.6,0)],dark)
      poly(d,[(2.6,0),(4,1.4),(5.4,0)],(0,0,0,0))
      if id=='violeta':
       poly(d,[(.9,6.8),(2.2,5.75),(5.8,5.75),(7.1,6.8),(6.2,8.55),(1.8,8.55)],dark)
       line(d,[(3,1.4),(2.8,4.7)],accent);line(d,[(5,1.4),(5.2,4.7)],accent)
      else:
       rect(d,3.8,1.5,4.2,10.55,dark);rect(d,3.95,1.5,4.08,10.55,accent)
       for x in (1.05,5.0):
        rect(d,x,6.3,x+1.9,8.7,shade(base,.72))
        line(d,[(x,6.3),(x+1.9,6.3)],accent,.25)
       if id in ('solar','puerto'):
        rect(d,.55,3.0,2.3,4.0,accent)
       elif id=='noche':rect(d,.6,3.2,2.7,3.8,accent);rect(d,5.1,3.2,7.4,3.8,accent)
      line(d,[(.55,2),(.3,5.8),(.65,9.7)],dark,.25)
     elif group==BODY and side=='back':
      line(d,[(.4,3),(2,2.6),(6,2.6),(7.6,3)],accent,.35)
      if id=='violeta':poly(d,[(2,0),(6,0),(6.5,3.4),(4,4.25),(1.5,3.4)],dark)
      if id=='puerto':rect(d,.8,4.2,7.2,4.75,hi)
   elif slot=='legs':
    f=Image.new('RGBA',(w*S,h*S));d=ImageDraw.Draw(f)
    if group==BODY:
     if side not in ('top','bottom'):
      rect(d,0,9.0,w,12,pants);rect(d,0,9.0,w,9.7,shade(pants,.65))
      if side=='front':rect(d,3.65,9.1,4.35,9.65,accent)
     elif side=='bottom':rect(d,0,0,w,h,pants)
    else:
     color=pants if side=='front' else shade(pants,.82)
     rect(d,0,0,w,h,color)
     if side not in ('top','bottom'):
      poly(d,[(.25,0),(1.7,0),(1.2,4.8),(0,7.4),(0,0)],pants_hi)
      line(d,[(w-.5,.2),(w-.6,5),(w-.5,10.8)],shade(pants,.7),.28)
      rect(d,0,10.65,w,12,shade(pants,.7))
      if id in ('bruma','duna','noche') and side in ('left','right'):
       rect(d,.4,3.2,w-.4,6.7,shade(pants,.73));rect(d,.4,3.2,w-.4,3.85,pants_hi)
      elif side in ('front','back'):
       poly(d,[(.4,1),(w-1.1,1),(w-1.1,2.2),(1.0,2.8)],shade(pants,.68))
      if id=='violeta' and side in ('left','right'):rect(d,0,2,.48,10.35,accent)
   else: # sneaker geometry is transparent above ankle
    f=Image.new('RGBA',(w*S,h*S));d=ImageDraw.Draw(f)
    if side=='bottom':rect(d,0,0,w,h,shade(shoe,.62))
    elif side!='top':
     rect(d,0,8.15,w,h,shoe)
     poly(d,[(0,8.15),(w,8.15),(w,9.15),(w*.45,9.7),(0,9.3)],base)
     rect(d,0,h-.6,w,h,shade(shoe,.68));rect(d,0,h-.95,w,h-.6,'#f3f2e8')
     if side=='front':
      for j in (9.1,9.65,10.2):line(d,[(1.1,j),(w-1.0,j)],shade(shoe,.48),.25)
      rect(d,.5,8.4,w-.5,8.73,accent)
     elif side=='back':rect(d,1.2,8.7,w-1.2,9.45,accent)
     else:poly(d,[(.25,10),(w*.65,8.85),(w-0.25,9.55),(w*.7,10.15),(.25,10.5)],accent)
   im.paste(f,(u*S,v*S))
 return im
def icon(id,slot):
 label,desc,b,da,hi,ac,pa,ph,sh=SETS[id];im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 outline='#192633'
 if slot=='chest':
  pts=[(16,13),(25,8),(39,8),(48,13),(57,30),(45,38),(43,30),(43,56),(21,56),(21,30),(19,38),(7,30)]
  d.polygon(pts,fill=da,outline=outline,width=2)
  d.polygon([(17,15),(25,11),(31,17),(31,53),(23,53),(23,26),(18,34),(11,29)],fill=b)
  d.polygon([(39,11),(47,15),(53,29),(46,34),(41,26),(41,53),(33,53),(33,17)],fill=b)
  d.polygon([(25,11),(19,17),(25,25),(31,17)],fill=hi)
  d.polygon([(39,11),(45,17),(39,25),(33,17)],fill=hi)
  d.rectangle((31,18,33,52),fill=ac)
  d.rectangle((24,38,28,44),fill=da);d.rectangle((36,38,40,44),fill=da)
  if id=='violeta':d.polygon([(24,38),(29,34),(35,34),(40,38),(38,45),(26,45)],fill=da)
  else:d.rectangle((23,28,29,30),fill=ac)
 elif slot=='legs':
  pts=[(18,9),(46,9),(49,55),(36,55),(32,34),(28,55),(15,55)]
  d.polygon(pts,fill=pa,outline=outline,width=2)
  d.polygon([(20,12),(30,12),(28,31),(25,51),(18,51)],fill=ph)
  d.rectangle((18,10,45,14),fill=shade(pa,.65));d.rectangle((29,11,34,13),fill=ac)
  d.line([(20,17),(27,20),(29,17)],fill=shade(pa,.65),width=2)
  d.line([(36,16),(40,20),(45,17)],fill=shade(pa,.65),width=2)
  if id in ('bruma','duna','noche'):
   d.rectangle((17,29,26,38),fill=shade(pa,.7));d.rectangle((17,29,26,31),fill=ph)
   d.rectangle((38,29,47,38),fill=shade(pa,.7));d.rectangle((38,29,47,31),fill=ph)
 elif slot=='feet':
  d.polygon([(8,37),(24,34),(30,22),(49,25),(51,37),(57,43),(57,51),(7,51)],fill=sh,outline=outline,width=2)
  d.polygon([(9,39),(23,36),(29,25),(48,27),(49,38),(43,43),(15,43)],fill=b)
  d.line([(15,41),(35,34),(43,39)],fill=ac,width=3)
  for y in range(27,36,3):d.line([(29,y),(38,y+1)],fill=sh,width=2)
  d.rectangle((8,47,56,49),fill='#f4f3ed')
 return im
def j(o):return json.dumps(o,indent=2,ensure_ascii=False).encode()+b'\n'
def generate():
 assets={};audit=[];layers={};icons={}
 for sid in SETS:
  for slot,layer in SLOTS.items():
   name=sid+'_'+slot;im=make_texture(sid,slot);ico=icon(sid,slot)
   namespace='nekomc:vestuario/'+name
   texture='assets/nekomc/textures/entity/equipment/'+layer+'/vestuario/'+name+'.png'
   assert im.size==(256,128)
   # Mask exact: no pixels outside declared face net, incl head cube and unused UV.
   mask=Image.new('L',im.size);d=ImageDraw.Draw(mask)
   for g in UV[slot]:
    for x,y,w,h in g.values():rect(d,x,y,x+w,y+h,255)
   a=im.getchannel('A')
   assert set(a.getdata())<=set((0,255)) and a.getbbox()
   assert not any(v and not m for v,m in zip(a.getdata(),mask.getdata()))
   assert not a.crop((0,0,64*S,16*S)).getbbox(),'head or unassigned UV contaminated'
   assert ico.size==(64,64) and ico.getchannel('A').getbbox()
   eq='assets/nekomc/equipment/vestuario/'+name+'.json'
   assets[texture]=png(im);assets[eq]=j({'layers':{layer:[{'texture':namespace}]}})
   assets['assets/nekomc/textures/item/vestuario/'+name+'.png']=png(ico)
   assets['assets/nekomc/models/item/vestuario/'+name+'.json']=j({'parent':'minecraft:item/generated','textures':{'layer0':'nekomc:item/vestuario/'+name}})
   assets['assets/nekomc/items/vestuario/'+name+'.json']=j({'model':{'type':'minecraft:model','model':'nekomc:item/vestuario/'+name}})
   audit.append({'id':name,'layer':layer,'size':im.size,'alpha':sorted(set(a.getdata())),'visible_texels':sum(v>0 for v in a.getdata()),'head_uv_empty':True})
   layers[(sid,slot)]=im;icons[(sid,slot)]=ico
 assert len(assets)==90 and len(audit)==18
 return assets,audit,layers,icons
def fnt(size,bold=False): 
 try:return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
 except OSError:return ImageFont.load_default(size=size)
def figure(layer,sid,side):
 # Neutral placeholder mannequin, not a copied skin; front/back exact UV sample.
 im=Image.new('RGBA',(16*S,32*S));d=ImageDraw.Draw(im)
 rect(d,4,0,12,8,'#b3a68f');rect(d,4,0,12,1.4,'#293943')
 if side=='front':
  rect(d,5.4,3.8,6.3,4.6,'#263944');rect(d,9.6,3.8,10.5,4.6,'#263944')
  rect(d,7,6,9,6.35,'#927f6b')
 rect(d,4,8,12,20,'#b3a68f');rect(d,0,8,4,20,'#b3a68f');rect(d,12,8,16,20,'#b3a68f')
 rect(d,4,20,8,32,'#b3a68f');rect(d,8,20,12,32,'#b3a68f')
 def put(img,uv,left,top,flip=False):
  x,y,w,h=uv;tex=img.crop((x*S,y*S,(x+w)*S,(y+h)*S))
  if flip:tex=tex.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  im.alpha_composite(tex,(left*S,top*S))
 chest=layer[(sid,'chest')];legs=layer[(sid,'legs')];feet=layer[(sid,'feet')]
 put(legs,BODY[side],4,8)
 put(chest,BODY[side],4,8);put(chest,ARM[side],0,8);put(chest,ARM[side],12,8,True)
 put(legs,LEG[side],4,20);put(legs,LEG[side],8,20,True)
 put(feet,LEG[side],4,20);put(feet,LEG[side],8,20,True)
 return im
def make_preview(out,layers,icons):
 canvas=Image.new('RGB',(1260,810),'#1c2633');d=ImageDraw.Draw(canvas)
 d.text((32,22),'NEKOMC / VESTUARIO URBANO',font=fnt(32,True),fill='#f3eee1')
 d.text((33,63),'6 conjuntos   •   18 prendas   •   cara y skin base intactas',font=fnt(17),fill='#92b4bd')
 for i,(sid,(label,desc,*colors)) in enumerate(SETS.items()):
  x=24+(i%3)*410;y=108+(i//3)*338
  d.rounded_rectangle((x,y,x+388,y+316),radius=15,fill='#273545',outline='#40556a')
  d.text((x+15,y+12),label.upper(),font=fnt(22,True),fill='#f1eddd')
  d.text((x+16,y+42),desc,font=fnt(14),fill='#a8bdc4')
  for j,side in enumerate(('front','back')):
   man=figure(layers,sid,side).resize((108,216),Image.Resampling.NEAREST);px=x+19+j*118;py=y+64
   canvas.paste(man,(px,py),man)
  for j,slot in enumerate(SLOTS):
   item=icons[(sid,slot)].resize((65,65),Image.Resampling.NEAREST);px=x+291;py=y+65+j*70
   canvas.paste(item,(px,py),item)
  d.text((x+33,y+286),'Frente',font=fnt(12),fill='#a8bdc4');d.text((x+145,y+286),'Espalda',font=fnt(12),fill='#a8bdc4')
 canvas.save(out)
def digest(b):return hashlib.sha256(b).hexdigest()
def patch_zip(path,assets):
 if path.exists():raise FileExistsError(path)
 with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
  for k,v in sorted(assets.items()):
   i=zipfile.ZipInfo(k,date_time=(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
 with zipfile.ZipFile(path) as z:assert z.testzip() is None and len(z.namelist())==len(assets) and all(z.read(k)==v for k,v in assets.items())
def apply(base,target,assets):
 if target.exists() or base.resolve()==target.resolve():raise FileExistsError(target)
 with zipfile.ZipFile(base) as b:
  assert b.testzip() is None and len(b.namelist())==len(set(b.namelist()))
  overlap=set(b.namelist())&set(assets)
  assert not overlap,f'Collision refused: {overlap}'
  with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
   for info in b.infolist():z.writestr(info,b.read(info.filename))
   for k,v in sorted(assets.items()):z.writestr(k,v)
  with zipfile.ZipFile(target) as z:
   assert z.testzip() is None and set(z.namelist())==set(b.namelist())|set(assets)
   assert all(b.read(k)==z.read(k) for k in b.namelist())
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--base',type=Path);ap.add_argument('--merged',type=Path);a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
 assets,audit,layers,icons=generate();patch=a.out/'NekoMC-Vestuario-v01-Assets.zip';patch_zip(patch,assets)
 make_preview(a.out/'Vista-Vestuario-v01.png',layers,icons)
 if a.base:
  assert a.merged;apply(a.base,a.merged,assets)
 # Verify paths and correct referential relationships (no native texture dependencies).
 for sid in SETS:
  for slot,layer in SLOTS.items():
   name=sid+'_'+slot;key='nekomc:vestuario/'+name
   eq=json.loads(assets['assets/nekomc/equipment/vestuario/'+name+'.json']);assert eq=={'layers':{layer:[{'texture':key}]}}
   item=json.loads(assets['assets/nekomc/items/vestuario/'+name+'.json']);assert item['model']['model']=='nekomc:item/vestuario/'+name
   model=json.loads(assets['assets/nekomc/models/item/vestuario/'+name+'.json']);assert model['textures']['layer0']==item['model']['model']
   assert 'assets/nekomc/textures/entity/equipment/'+layer+'/vestuario/'+name+'.png' in assets
   assert 'assets/nekomc/textures/item/vestuario/'+name+'.png' in assets
 result={'status':'PASS','original_outfits':6,'original_garments':18,'asset_entries':len(assets),'equipment_uv':'64x32 scaled 4x (256x128)','head_untouched':True,'binary_alpha':True,'references_valid':True,'sha256':digest(patch.read_bytes()),'sha1':hashlib.sha1(patch.read_bytes()).hexdigest(),'pack_native_assets_written':0,'world_changes':0,'runtime_validation':'pending in Minecraft client','assets':audit}
 (a.out/'QA-Vestuario-v01.json').write_bytes(j(result));print(json.dumps({k:v for k,v in result.items() if k!='assets'},ensure_ascii=False))
if __name__=='__main__':main()
