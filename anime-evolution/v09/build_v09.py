"""NekoMC CEL INTERFACE v09: original vector-like catalogue icons, no global GUI or model edits."""
from pathlib import Path
from PIL import Image, ImageDraw
import argparse, copy, hashlib, io, json, zipfile, re
P='assets/nekomc/textures/item/menu_nav/'
BASE_SHA='72ebcc5b84948b469690fe7f961beb05590cb6264b455c1251da8fa917b8055d'
ROWS={
'todo/all':'TOD','ciudad/all':'CIU','interiores/all':'INT','industria/all':'IND','ambiente/all':'AMB','sociedad/all':'SOC','atrezzo/all':'ATR','plantas/all':'PLA','transporte/all':'TRA','materiales/all':'MAT','colecciones/all':'COL','archivo/all':'ARC','federal/all':'FED','equipo/all':'EQU','comisaria/all':'COM','iluminacion/all':'LUZ','plantas/palmeras':'PAL','plantas/hotel':'HOT','plantas/jardin':'JAR','plantas/flores':'FLO','plantas/macetas':'MAC','transporte/compacto':'CPT','transporte/sedan':'SED','transporte/coupe':'CPE','transporte/suv':'SUV','transporte/muscle':'MUS','transporte/deportivo':'DEP','transporte/clasico':'CLA','transporte/super':'SUP','transporte/todoterreno':'4X4','transporte/furgoneta':'FUR','transporte/moto':'MOT','transporte/bicicleta':'BIC','transporte/aereo':'AER','transporte/marino':'MAR','transporte/servicio':'SER','colecciones/ceo':'OFI','colecciones/tech':'TEC','colecciones/villa':'VIV','colecciones/diamond':'LUJ','colecciones/tuners':'TAL','colecciones/utileria':'ATR','colecciones/faro':'FAR','colecciones/vial':'VIA','back/all':'VOL'}
GLYPH={'A':'010101111101101','B':'110101110101110','C':'011100100100011','D':'110101101101110','E':'111100110100111','F':'111100110100100','G':'011100101101011','H':'101101111101101','I':'111010010010111','J':'001001001101010','K':'101101110101101','L':'100100100100111','M':'101111111101101','N':'101111111111101','O':'010101101101010','P':'110101110100100','Q':'010101101111011','R':'110101110101101','S':'011100010001110','T':'111010010010010','U':'101101101101111','V':'101101101101010','W':'101101111111101','X':'101101010101101','Y':'101101010010010','Z':'111001010100111','4':'101101111001001'}
COLORS={'plantas':'#76dfae','transporte':'#62cfec','colecciones':'#b4a2ff','materiales':'#b4a2ff','industria':'#ffb56a','federal':'#84adc9','comisaria':'#8caeff','iluminacion':'#ffca74','equipo':'#f1a4ac','atrezzo':'#e6a2ce'}
def sha(path,alg='sha256'):
 h=hashlib.new(alg)
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def icon(route,active):
 group,sub=route.split('/')
 c=COLORS.get(group,'#a6d9f5'); ink='#112239'; white='#f4f6fb'; gold='#ffdc8a'
 im=Image.new('RGBA',(64,64)); d=ImageDraw.Draw(im)
 # clipped-corner anodized card, ink outline, broad two-tone planes, no noise or glow
 d.polygon([(7,0),(57,0),(63,6),(63,56),(56,63),(6,63),(0,57),(0,7)],fill=gold if active else '#67849c')
 d.polygon([(8,3),(56,3),(60,7),(60,55),(55,60),(7,60),(3,56),(3,8)],fill='#182a42')
 d.polygon([(8,3),(56,3),(60,7),(60,30),(3,41),(3,8)],fill='#304966' if not active else '#544b3e')
 d.polygon([(3,49),(60,36),(60,55),(55,60),(7,60),(3,56)],fill='#142236')
 d.rectangle((7,6,56,8),fill=c)
 if active:
  d.polygon([(3,12),(9,12),(9,24),(3,29)],fill=gold)
  d.polygon([(55,12),(60,12),(60,29),(55,24)],fill=gold)
 # small clean cel-shaded pictogram, distinct root groups; labels remain readable at 16 logical pixels.
 def poly(points,fill=c): d.polygon(points,fill=fill)
 def line(points,fill=c,width=4):d.line(points,fill=fill,width=width,joint='curve')
 def rect(coords,fill=c):d.rectangle(coords,fill=fill)
 def circ(coords,fill=c):d.ellipse(coords,fill=fill)
 if group=='transporte':
  if sub=='aereo':poly([(32,12),(36,12),(37,21),(49,26),(49,30),(36,28),(36,34),(28,34),(28,28),(15,30),(15,26),(27,21),(28,12)])
  elif sub=='marino':poly([(15,25),(49,25),(42,33),(22,33)]);poly([(25,23),(25,13),(39,23)],white);rect((31,12,33,24),white)
  elif sub in ('moto','bicicleta'):
   circ((13,25,24,36));circ((40,25,51,36));circ((16,28,21,33),ink);circ((43,28,48,33),ink);line([(18,30),(28,19),(38,30),(18,30),(30,24),(43,30)],c,3);line([(37,17),(42,17),(45,27)],white,3)
  else:
   top=14 if sub in ('suv','furgoneta','todoterreno') else 19
   roof=[(21,top),(39,top),(46,24)] if sub!='furgoneta' else [(19,top),(45,top),(48,24)]
   poly([(13,27),(18,24)]+roof+[(51,26),(51,33),(13,33)]);poly([(23,top+3),(36,top+3),(41,24),(20,24)],white);circ((18,29,26,37),ink);circ((39,29,47,37),ink)
   if sub=='servicio':rect((29,12,35,16),gold)
 elif group=='plantas':
  if sub=='palmeras':line([(32,35),(33,20)],c,5);poly([(33,20),(14,20),(21,14),(33,15),(43,12),(51,19),(39,19),(49,25),(35,22),(22,26)])
  elif sub=='macetas':poly([(20,24),(44,24),(40,35),(24,35)]);line([(32,24),(32,12)],white,3);poly([(32,23),(16,19),(19,13),(29,17),(32,22)]);poly([(32,20),(47,11),(49,18),(37,22)])
  elif sub=='flores':circ((20,13,35,28));circ((30,13,45,28));circ((24,23,40,36));circ((27,19,37,29),gold)
  else:poly([(32,11),(47,19),(42,29),(32,35),(20,30),(17,19)]);line([(32,34),(32,17),(40,19)],white,3)
 elif group in ('ciudad','federal','industria','comisaria'):
  if group=='federal':poly([(14,20),(32,12),(50,20)]);rect((19,22,45,25));[rect((x,25,x+4,35)) for x in (20,30,40)];rect((15,35,49,37))
  elif group=='comisaria':poly([(32,12),(48,17),(45,29),(32,37),(19,29),(16,17)]);poly([(32,17),(35,24),(42,24),(36,28),(38,33),(32,29),(26,33),(28,28),(22,24),(29,24)],white)
  else:rect((15,23,26,36));rect((28,13,39,36));rect((41,20,49,36));[rect((x,y,x+3,y+3),white) for x,y in [(19,26),(32,17),(32,24),(44,24)]]
 elif group=='interiores':rect((15,23,49,34));rect((17,17,29,25));rect((31,17,47,25));rect((17,34,21,37));rect((43,34,47,37))
 elif group in ('iluminacion','ambiente'):poly([(32,12),(46,23),(39,31),(25,31),(18,23)]);rect((27,32,37,36));line([(32,14),(32,26)],white,3)
 elif group=='sociedad':circ((25,11,39,25));poly([(19,36),(20,29),(26,24),(38,24),(44,29),(45,36)])
 elif group=='equipo':poly([(23,13),(29,17),(35,17),(41,13),(50,21),(44,27),(41,24),(41,36),(23,36),(23,24),(20,27),(14,21)]);line([(26,17),(32,24),(38,17)],white,3)
 elif group=='back':poly([(14,24),(29,12),(29,19),(50,19),(50,29),(29,29),(29,36)])
 elif group in ('colecciones','materiales','archivo','atrezzo'):
  if sub=='tech':rect((17,13,47,35));rect((21,17,43,31),ink);line([(24,25),(29,25),(33,20),(38,28)],white,3)
  elif sub=='faro':poly([(26,19),(38,19),(44,35),(20,35)]);rect((23,13,41,20));line([(17,15),(10,12)],white,3);line([(47,15),(54,12)],white,3)
  elif sub in ('villa','ceo'):poly([(14,25),(32,12),(50,25)]);rect((20,25,44,36));rect((29,27,35,36),ink)
  elif sub=='vial':poly([(24,13),(40,13),(49,36),(15,36)]);line([(32,14),(32,20)],white,3);line([(32,25),(32,34)],white,3)
  elif sub=='diamond':poly([(23,14),(41,14),(49,22),(32,36),(15,22)]);line([(15,22),(49,22)],white,3);line([(23,14),(32,36),(41,14)],white,2)
  elif group=='archivo':rect((16,16,48,36));rect((19,19,45,24),white);rect((27,25,37,28),ink)
  else:poly([(32,12),(50,20),(32,29),(14,20)]);poly([(14,22),(30,30),(30,37),(14,29)]);poly([(34,30),(50,22),(50,29),(34,37)],white)
 else:
  for x,y in [(18,13),(35,13),(18,26),(35,26)]:rect((x,y,x+12,y+9))
 # label geometry is exact pixel-aligned, deliberately not antialiased at 16px UI scale
 for i,ch in enumerate(ROWS[route]):
  for j,v in enumerate(GLYPH[ch]):
   if v=='1':
    x=9+i*16+(j%3)*4;y=39+(j//3)*4
    rect((x,y,x+3,y+3),gold if active else white)
 return im
def encode(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def patch(source,out,expected_sha=None,preview=None):
 source,out=Path(source),Path(out)
 assert source.resolve()!=out.resolve() and not out.exists()
 if expected_sha:assert sha(source)==expected_sha,'Unexpected base pack'
 with zipfile.ZipFile(source) as src:
  names=set(src.namelist());assert len(names)==len(src.namelist()) and src.testzip() is None
  expected={P+r+'/'+s+'.png' for r in ROWS for s in ('normal','active')}
  assert {n for n in names if n.startswith(P) and n.endswith('.png')}==expected
  mods={}
  for route in ROWS:
   for state in ('normal','active'):
    n=P+route+'/'+state+'.png';assert n+'.mcmeta' not in names
    # Every unchanged item definition and model must still point to exact texture.
    key='menu_nav/'+route+'/'+state
    item=json.loads(src.read('assets/nekomc/items/'+key+'.json'))
    model=json.loads(src.read('assets/nekomc/models/item/'+key+'.json'))
    assert item['model']['model']=='nekomc:item/'+key and model['textures']['layer0']=='nekomc:item/'+key
    img=icon(route,state=='active');assert img.size==(64,64) and img.getpixel((0,0))[3]==0
    mods[n]=encode(img);assert mods[n]!=src.read(n)
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL INTERFACE v09 | original Japanese-tech catalogue';mods['pack.mcmeta']=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
  with zipfile.ZipFile(out,'w') as dst:
   for i in src.infolist():dst.writestr(copy.copy(i),mods.get(i.filename,src.read(i.filename)))
  with zipfile.ZipFile(out) as dst:
   assert dst.testzip() is None and set(dst.namelist())==names
   diff={n for n in names if dst.read(n)!=src.read(n)}
   assert diff==set(mods)
   assert all(dst.read(P+r+'/normal.png')!=dst.read(P+r+'/active.png') for r in ROWS)
   # Preview at both 1:1 logical gui resolution and enlarged export. Schematic, not a game screenshot.
   if preview:
    canvas=Image.new('RGB',(90*9,88*10),'#c6c6c6');d=ImageDraw.Draw(canvas)
    for i,r in enumerate(ROWS):
     x=(i%9)*90;y=(i//9)*176
     for k,state in enumerate(('normal','active')):
      yy=y+k*88;im=Image.open(io.BytesIO(dst.read(P+r+'/'+state+'.png'))).convert('RGBA')
      canvas.paste(im,(x+4,yy+3),im)
      small=im.resize((16,16),Image.Resampling.NEAREST);canvas.paste(small,(x+70,yy+20),small)
      d.text((x+4,yy+67),ROWS[r]+' '+('ON' if k else 'OFF'),fill='#142236')
    canvas.save(preview)
 return {'status':'PASS','pack_sha1':sha(out,'sha1'),'pack_sha256':sha(out),'source_pack_sha256':sha(source),'menu_routes':len(ROWS),'menu_icons':len(expected),'changed_entries':len(mods),'total_entries':len(names),'native_model_changes':0,'native_blockstate_changes':0,'world_changes':0,'runtime_validation':'pending Minecraft; existing 54-slot layout and plugin unchanged'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--base-sha',default=BASE_SHA);a=p.parse_args()
 q=patch(a.source,a.output,a.base_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps(q))

