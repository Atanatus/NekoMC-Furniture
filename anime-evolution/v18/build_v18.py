"""CEL BISTRO v18 - original illustrated food and ingredients; no native pixels used."""
from pathlib import Path
import sys,math,io,zipfile,copy,json,argparse
from PIL import Image,ImageDraw
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'v16'))
from build_v16 import Icon,encode,digest,ITEM

def fish(kind):
 i=Icon(); colors={'cod':('#91b9bd','#4d7888','#d0e4d7','#345260'),'salmon':('#e88c88','#a94e66','#ffe2c8','#644051'),'tropical_fish':('#ee893e','#ab4d40','#fff3bf','#62374a')}
 base,shadow,light,ink=colors[kind]
 # Fins and branching tail, then body. Head faces upper right.
 i.path((20,38),[(8,31),(6,49),(11,58),(23,48)],shadow,ink,2)
 i.path((29,27),[(25,11),(37,10),(43,22)],base,ink,1.8)
 i.path((31,44),[(37,52),(44,48),(42,37)],shadow,ink,1.8)
 i.path((17,42),[(25,22,42,12,53,18),(64,25,57,38,47,44),(35,50,24,49,17,42)],base,ink,2.1)
 i.path((56,24),[(58,37,48,44,37,46),(28,48,22,47,18,42),(35,44,51,37,56,24)],shadow)
 i.path((23,36),[(31,24,42,19,49,21),(43,25,34,32,28,37),(25,39,23,38,23,36)],light)
 if kind=='tropical_fish':
  for x,y in [(31,32),(43,25)]:
   i.path((x-2,y-5),[(x+4,y-8),(x+6,y-2,x+4,y+6,x+1,y+12),(x-4,y+13),(x-1,y+4,x-2,y-5,x-2,y-5)],'#fff0d3',ink,.8)
 else:
  for x,y in [(29,35),(36,31),(40,38)]:i.line([(x-2,y-3),(x+1,y),(x-2,y+3)],shadow,1.3)
 i.ellipse((48,23,53,28),ink);i.ellipse((49,23,51,25),'#fff4d8')
 i.line([(53,33),(57,31)],ink,1.2)
 return i.final()

def cooked_fish(salmon=False):
 i=Icon();ink='#64392c';base='#e48965' if salmon else '#e4bb83';shade='#a74942' if salmon else '#ae7853'
 i.path((8,38),[(17,23,33,12,46,15),(60,19,60,29,53,38),(46,47,28,56,15,50),(9,47,7,43,8,38)],base,ink,2.4)
 i.path((11,43),[(27,48,43,35,55,26),(59,33,51,42,43,46),(32,52,21,55,15,50)],shade)
 i.path((13,36),[(21,26,34,18,45,19),(37,26,25,33,19,39),(16,41,12,40,13,36)],'#ffe1b4')
 for x,y in [(26,28),(33,33),(40,38)]:i.line([(x-3,y-6),(x+5,y+5)],'#7e4c3b',2.3)
 i.path((13,47),[(23,52,37,46,44,42),(39,50,27,56,17,53)],'#6d554b')
 return i.final()

def puffer():
 i=Icon();ink='#62442e'
 for a in range(0,360,36):
  t=math.radians(a);p=lambda r,k:(32+r*math.cos(t+k),32+r*math.sin(t+k))
  i.path(p(20,-.16),[p(28,0),p(20,.16)],'#dfb25b',ink,1.2)
 i.ellipse((10,11,54,54),'#e9b957',ink,2.1)
 i.path((51,23),[(59,39,47,53,33,53),(22,53,16,48,12,39),(30,49,44,38,51,23)],'#a86b40')
 i.path((14,26),[(16,17,29,13,36,16),(40,19,35,25,28,29),(19,34,14,30,14,26)],'#fff1ba')
 i.ellipse((22,24,30,33),'#fff7dd',ink,1.2);i.ellipse((36,24,44,33),'#fff7dd',ink,1.2)
 i.ellipse((25,27,29,32),'#3e2e33');i.ellipse((39,27,43,32),'#3e2e33')
 i.ellipse((29,36,37,41),'#8f5436',ink,1)
 return i.final()

def poultry(kind,cooked):
 i=Icon();ink='#59352f';base=('#c17a3d' if kind=='chicken' else '#aa643c') if cooked else ('#f2b5a3' if kind=='chicken' else '#d79c94');shade=('#854126' if cooked else '#ac6671');highlight='#ffde9a' if cooked else '#ffe1cc'
 if kind=='chicken':
  i.path((25,39),[(17,43),(12,49),(8,46),(5,50),(8,56),(16,58),(20,53),(31,45)],'#f1d9a8',ink,1.8)
  i.path((22,40),[(15,29,25,12,39,9),(51,6,59,17,56,28),(54,41,41,49,29,48),(23,47,22,44,22,40)],base,ink,2.2)
  i.path((55,19),[(59,37,42,50,29,48),(23,47,22,44,22,43),(39,43,49,32,55,19)],shade)
  i.path((24,26),[(29,16,40,12,46,14),(39,19,34,24,32,30),(28,34,24,33,24,26)],highlight)
 else:
  i.path((21,35),[(10,41),(7,48),(11,54),(17,51),(28,43)],'#f1d9a8',ink,1.8)
  i.path((18,33),[(18,19,28,16,36,18),(42,7,55,10,57,22),(60,35,52,43,43,49),(31,56,21,48,18,33)],base,ink,2.2)
  i.path((55,17),[(62,32,52,46,43,49),(31,56,24,48,21,42),(38,45,51,32,55,17)],shade)
  i.path((22,30),[(27,22,34,23,37,24),(41,16,46,15,50,17),(46,23,41,32,34,35),(27,38,23,36,22,30)],highlight)
 if cooked:
  for x,y in [(37,24),(43,31),(33,37)]:i.line([(x-4,y-4),(x+4,y+3)],'#78412a',2)
 return i.final()

def mutton(cooked):
 i=Icon();ink='#633839';base='#aa573b' if cooked else '#d96670';shade='#723c32' if cooked else '#9c3e55';fat='#e8ca98' if cooked else '#ffdfc8'
 i.path((20,37),[(8,46),(8,54),(15,56),(31,45)],fat,ink,1.9)
 i.path((18,36),[(12,24,21,12,36,9),(48,7,57,16,58,27),(57,40,47,48,35,47),(29,47,23,43,18,36)],base,ink,2.3)
 i.path((54,19),[(62,36,48,49,35,47),(26,45,20,41,18,36),(38,43,49,32,54,19)],shade)
 i.path((20,25),[(24,14,36,13,44,14),(34,19,28,25,26,32),(22,33,20,30,20,25)],fat)
 i.path((33,27),[(38,22,44,24,45,30),(44,37,36,38,33,33)],fat,ink,1)
 if cooked:
  for x,y in [(29,23),(42,20),(35,39)]:i.line([(x-4,y-4),(x+3,y+3)],'#713a2a',1.8)
 return i.final()

def egg(kind):
 i=Icon();base,shadow,light,ink,freckle={'egg':('#f5e4bd','#c7aa85','#fff9da','#68554a','#caad93'),'brown_egg':('#c58b61','#8b593f','#f4bd86','#684538','#945b4b'),'blue_egg':('#9bc8d1','#6196a8','#dcf5ee','#425c72','#6eacba')}[kind]
 i.path((31,6),[(41,6,50,24,52,37),(54,51,45,58,31,58),(17,58,9,49,12,36),(15,22,23,7,31,6)],base,ink,2.1)
 i.path((42,16),[(52,28,55,43,48,51),(42,59,25,58,18,52),(39,52,47,38,42,16)],shadow)
 i.path((18,36),[(20,25,26,13,32,12),(34,14,28,21,26,28),(24,35,23,42,19,41),(17,41,17,38,18,36)],light)
 for x,y,r in [(36,25,1.1),(43,37,1.2),(27,46,1.0),(32,32,1.)]:i.ellipse((x-r,y-r,x+r,y+r),freckle)
 return i.final()

def bowl(kind):
 i=Icon();ink='#604532'
 i.path((6,27),[(6,45,14,54,31,56),(48,56,58,47,58,27)],'#b27643',ink,2.2)
 i.path((56,32),[(54,48,45,55,32,55),(21,55,15,52,11,45),(27,50,45,42,56,32)],'#76482e')
 i.ellipse((6,15,58,39),'#e2b477',ink,2)
 i.ellipse((11,20,53,35),'#5f432e',ink,1)
 if kind!='bowl':
  soup={'mushroom_stew':'#bd965f','beetroot_soup':'#b74662','rabbit_stew':'#d99b51','suspicious_stew':'#80965b'}[kind]
  i.ellipse((12,21,52,35),soup)
  i.line([(17,25),(25,23),(37,23)],'#f0c98e' if kind!='beetroot_soup' else '#ff9fa4',1.4)
  if kind=='mushroom_stew':
   for x,y in [(20,27),(39,28)]:
    i.path((x-4,y+2),[(x-3,y-1),(x+1,y-1),(x+2,y+3)],'#fff1c2',ink,.8)
    i.path((x-6,y-1),[(x-5,y-7,x+5,y-7,x+7,y-1),(x+4,y+1,x-4,y+1,x-6,y-1)],'#9e5e3b',ink,.8)
  elif kind=='beetroot_soup':
   for x,y in [(22,28),(37,28),(31,24)]:i.path((x-3,y),[(x,y-2),(x+4,y),(x+2,y+3)],'#e98b8e')
   i.line([(25,31),(32,32),(39,30)],'#e6e5bb',1.5)
  elif kind=='rabbit_stew':
   for x,y,col in [(20,28,'#ebc081'),(30,26,'#d66f36'),(40,29,'#e4ce96'),(34,31,'#70a451')]:i.path((x-4,y),[(x-1,y-3),(x+4,y-1),(x+3,y+3),(x-2,y+3)],col,ink,.7)
  else:
   for x,y,col in [(20,28,'#eaca7b'),(32,26,'#b993d3'),(42,29,'#dc9c65')]:i.ellipse((x-3,y-2,x+3,y+2),col,ink,.7)
   i.line([(25,31),(31,29),(38,32)],'#c0d38d',1.5)
 i.path((11,36),[(22,41,36,41,48,37),(45,42,27,45,15,41)],'#e9bc83')
 return i.final()

def honey():
 i=Icon();ink='#73503a'
 i.path((23,15),[(23,10),(41,10),(41,15),(45,20),(49,24),(49,51),(44,56),(20,56),(15,51),(15,24),(19,20)],'#cfe2df',ink,2)
 i.path((18,28),[(28,25,38,32,46,27),(46,51),(42,53),(22,53),(18,50)],'#e4a137','#aa692b',1.2)
 i.path((38,30),[(45,28),(46,50),(41,53),(27,53),(36,48,40,37,38,30)],'#ab5f24')
 i.path((20,30),[(21,27,24,29,25,31),(24,40),(22,45),(20,43)],'#ffe8a0')
 i.path((21,9),[(22,5),(42,5),(44,9),(43,15),(21,15)],'#a3794d',ink,1.6)
 for x in [25,31,37]:i.line([(x,7),(x,12)],'#e1b779',1.2)
 i.line([(20,20),(17,26),(17,36)],'#f7fff0',2)
 return i.final()

def kelp():
 i=Icon();ink='#334e36'
 for dx,dy,col in [(-5,5,'#476549'),(4,-4,'#7d8850'),(0,0,'#426f47')]:
  def p(x,y):return(x+dx,y+dy)
  i.path(p(13,17),[p(46,10),p(53,17),p(47,44),p(53,49),p(20,54),p(13,48),p(18,30)],col,ink,1.8)
  i.path(p(16,18),[p(46,13),p(40,19),p(24,22),p(22,43),p(18,45)],'#acc07b')
  i.path(p(45,21),[p(48,26),p(44,42),p(49,48),p(23,51),p(27,45),p(39,44)],'#314b3d')
  for y in [28,35,42]:i.line([p(24,y),p(39,y-4)],'#6f945b',1.1)
 return i.final()

def artwork():
 return {'cod':fish('cod'),'cooked_cod':cooked_fish(),'salmon':fish('salmon'),'cooked_salmon':cooked_fish(True),'tropical_fish':fish('tropical_fish'),'pufferfish':puffer(),'chicken':poultry('chicken',False),'cooked_chicken':poultry('chicken',True),'rabbit':poultry('rabbit',False),'cooked_rabbit':poultry('rabbit',True),'mutton':mutton(False),'cooked_mutton':mutton(True),**{k:egg(k) for k in ('egg','brown_egg','blue_egg')},**{k:bowl(k) for k in ('bowl','mushroom_stew','beetroot_soup','rabbit_stew','suspicious_stew')},'honey_bottle':honey(),'dried_kelp':kelp()}

def apply(source,native,out,expected_sha=None,preview=None):
 source,native,out=map(Path,(source,native,out));assert not out.exists() and source!=out
 if expected_sha:assert digest(source)==expected_sha
 art=artwork();mods={};stats=[]
 assert len(art)==22 and len({encode(im) for im in art.values()})==22
 with zipfile.ZipFile(source) as src,zipfile.ZipFile(native) as n:
  names=set(src.namelist());nv=set(n.namelist());assert src.testzip() is None and len(names)==len(src.namelist())
  for key,im in art.items():
   path=ITEM+key+'.png';assert path in names and path in nv and path+'.mcmeta' not in names and path+'.mcmeta' not in nv,key
   item=json.loads(n.read('assets/minecraft/items/'+key+'.json'))
   mdl=json.loads(n.read('assets/minecraft/models/item/'+key+'.json'))
   assert item['model']=={'type':'minecraft:model','model':'minecraft:item/'+key},key
   assert mdl['parent'].removeprefix('minecraft:')=='item/generated' and set(mdl['textures'])=={'layer0'} and mdl['textures']['layer0'].removeprefix('minecraft:')=='item/'+key,key
   a=np.array(im);assert im.size==(64,64);bbox=im.getchannel('A').getbbox()
   assert bbox and min(bbox[:2])>=1 and max(bbox[2:])<=63,(key,bbox)
   coverage=float(np.mean(a[:,:,3]>127));assert .12<coverage<.70,(key,coverage)
   small=im.resize((16,16),Image.Resampling.LANCZOS);assert np.sum(np.array(small)[:,:,3]>127)>24,key
   mods[path]=encode(im);assert mods[path]!=src.read(path)
   stats.append({'id':key,'size':[64,64],'coverage':round(coverage,3)})
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL BISTRO v18 | illustrated culinary collection';mods['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():dst.writestr(copy.copy(info),mods.get(info.filename,src.read(info.filename)))
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names
   assert all(dst.read(k)==mods.get(k,src.read(k)) for k in names)
 if preview:
  canvas=Image.new('RGB',(960,760),'#243246');d=ImageDraw.Draw(canvas);d.text((24,12),'NEKOMC CEL BISTRO v18 | original cel illustrations',fill='#f9e6c6')
  for j,(key,im) in enumerate(art.items()):
   x=24+(j%6)*155;y=42+(j//6)*170
   big=im.resize((112,112),Image.Resampling.LANCZOS);canvas.paste(big,(x,y),big)
   small=im.resize((16,16),Image.Resampling.LANCZOS);canvas.paste(small,(x+115,y+91),small)
   d.text((x,y+118),key,fill='#dce7f4')
  canvas.save(preview)
 return {'status':'PASS','bistro_icons':len(art),'original_art':True,'models_unchanged':True,'native_ids_preserved':True,'entries_changed':len(mods),'total_entries':len(names),'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'world_changes':0,'runtime_validation':'pending client','icons':stats}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha');a=p.parse_args()
 q=apply(a.source,a.native,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))

