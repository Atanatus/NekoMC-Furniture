"""Original NekoMC stadium interior modules. Namespaced additive assets and append-only catalogue candidate."""
from pathlib import Path
import argparse,collections,copy,hashlib,io,json,math,zipfile
from PIL import Image,ImageDraw,ImageFont
R='assets/nekomc/'
PAL={'navy':(44,63,87),'petrol':(47,108,113),'amber':(224,149,66),'graphite':(43,49,60),'steel':(155,174,183),'chrome':(201,218,222),'porcelain':(230,235,229),'shadow':(92,112,123),'water':(79,142,163),'wood':(160,115,74),'gold':(213,169,74),'grass':(89,145,98),'red':(151,57,62),'cream':(242,228,199),'screen':(29,48,68),'rubber':(54,58,66)}
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def js(j):return (json.dumps(j,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def shift(c,d):return tuple(max(0,min(255,x+d)) for x in c)
def tex(name,c):
 im=Image.new('RGB',(32,32),c);d=ImageDraw.Draw(im)
 d.rectangle((0,0,31,2),fill=shift(c,9));d.polygon([(0,23),(17,26),(31,20),(31,31),(0,31)],fill=shift(c,-7))
 if name in ('steel','chrome','shadow','water'):d.polygon([(4,0),(7,0),(31,23),(31,27)],fill=shift(c,11))
 if name=='wood':
  for x,y in [(3,8),(5,18),(14,26)]:d.line((x,y,x+12,y-2),fill=shift(c,-11))
 if name=='screen':
  for i,w in [(5,22),(11,12),(17,25)]:d.rectangle((3,i,3+w,i+1),fill=(83,153,167))
  d.rectangle((21,21,28,27),fill=(218,156,76))
 return png(im)
class M:
 def __init__(self,id,title,category,detail,front='north/-z',surface=0):
  self.id=id;self.title=title;self.cat=category;self.detail=detail;self.front=front;self.surface=surface;self.E=[]
 def b(self,a,b,t,faces=('north','south','east','west','up','down')):
  assert all(0<=v<=32 for v in a+b) and all(a[i]<b[i] for i in range(3)),(self.id,a,b)
  assert t in PAL
  self.E.append({'from':list(a),'to':list(b),'faces':{f:{'uv':[0,0,16,16],'texture':'#'+t} for f in faces}});return self
 def bounds(self):return [[min(e['from'][i] for e in self.E) for i in range(3)],[max(e['to'][i] for e in self.E) for i in range(3)]]
 def j(self):
  used=sorted({f['texture'][1:] for e in self.E for f in e['faces'].values()})
  return {'ambientocclusion':True,'textures':{'particle':'nekomc:block/stadium/interior/'+used[0],**{t:'nekomc:block/stadium/interior/'+t for t in used}},'elements':self.E,'display':{'gui':{'rotation':[25,210,0],'scale':[.65,.65,.65]},'fixed':{'scale':[.65,.65,.65]}}}
 def row(self):
  bounds=self.bounds();return '\t'.join(map(str,[self.id,self.title,self.cat,'floor',*bounds[0],*bounds[1],0,self.surface]))
def create():
 out=[]
 def new(id,title,cat,detail,front='north/-z',surface=0):
  q=M('estadio_'+id,title,cat,detail,front,surface);out.append(q);return q
 # Individual private toilet, full bowl ring with visibly open recessed bowl.
 m=new('inodoro','Estadio | Inodoro ceramico','Interiores','Standalone enclosed-cubicle sanitary fixture; standing access at front, no real plumbing')
 m.b([3,0,5],[13,3,14],'porcelain').b([4,3,4],[12,7,12],'porcelain')
 m.b([2,7,2],[14,9,13],'porcelain').b([3,9,3],[13,9.3,12],'shadow')
 for a,b in [([2,9,2],[14,10,4]),([2,9,11],[14,10,13]),([2,9,4],[4,10,11]),([12,9,4],[14,10,11])]:m.b(a,b,'porcelain')
 m.b([3,3,12],[13,15,16],'porcelain').b([2.5,15,11.5],[13.5,16,16],'porcelain').b([10,13,11.8],[12,14,12],'chrome')
 # Triple urinal bank integrated in one root, 2m wide.
 m=new('urinarios_3','Estadio | Bateria tres urinarios 2x1','Interiores','Three compact urinals, common back/service panel; standing area north')
 m.b([0,0,13],[32,24,16],'porcelain').b([0,0,12.5],[32,1,16],'steel')
 for x in (1,11,21):
  m.b([x,7,5],[x+10,9,14],'porcelain').b([x+1,9,6],[x+9,10,12],'shadow')
  m.b([x,9,5],[x+10,11,7],'porcelain').b([x,9,7],[x+1,18,14],'porcelain').b([x+9,9,7],[x+10,18,14],'porcelain')
  m.b([x+1,10,12],[x+9,18,14],'porcelain').b([x+4,18,11],[x+6,21,13],'chrome')
 # Shower service fixture; user stands on a separate front tile, not inside blocked model footprint.
 m=new('ducha','Estadio | Ducha de panel inox','Interiores','Shower head and controls on back service panel; keep one real user tile north; water not simulated')
 m.b([2,0,12],[14,1.5,16],'steel').b([5,1.5,13],[11,29,16],'steel').b([7,3,11.5],[9,27,13],'chrome')
 m.b([5,14,11],[11,18,13],'graphite').b([6,15,10.5],[10,17,11],'chrome')
 m.b([7,26,4],[9,28,13],'chrome').b([5,26,2],[11,27.5,7],'steel').b([5.5,25.8,2.5],[10.5,26,6.5],'shadow')
 # Double washbasin with two bowls and mirror panels.
 m=new('lavabo_doble','Estadio | Lavamanos doble 2x1','Interiores','Two sinks and mirrors; public approach north')
 m.b([0,0,4],[32,11,15],'graphite').b([0,11,1],[32,12.5,16],'steel')
 for x in (2,18):
  m.b([x,12.5,2],[x+12,13,11],'shadow')
  for a,b in [([x,13,2],[x+12,14,3.5]),([x,13,9.5],[x+12,14,11]),([x,13,3.5],[x+1.5,14,9.5]),([x+10.5,13,3.5],[x+12,14,9.5])]:m.b(a,b,'porcelain')
  m.b([x+5,12.5,11],[x+7,17,13],'chrome').b([x+5,16,8],[x+7,17,13],'chrome')
  m.b([x-1,17,14],[x+13,29,16],'graphite').b([x,18,13.8],[x+12,28,14],'water')
 # Elite two-compartment locker, integrated bench and neutral shirt silhouette.
 m=new('taquilla_elite','Estadio | Taquilla elite doble 2x1','Interiores','Two team locker spaces with storage/bench/jersey; approach north')
 m.b([0,0,11],[32,31.5,16],'navy').b([0,0,1],[32,2,16],'graphite')
 for x in (0,16):
  m.b([x,2,1],[x+1,31,16],'graphite').b([x+15,2,1],[x+16,31,16],'graphite')
  m.b([x+1,7,1],[x+15,9,14],'wood').b([x+1,25,5],[x+15,26.5,15],'wood')
  m.b([x+1,29,1],[x+15,31,16],'navy').b([x+5,29.3,.8],[x+11,30.5,1],'amber')
  m.b([x+7,19,10],[x+9,25,11],'chrome')
  m.b([x+4,13,10],[x+12,19,11],'petrol').b([x+2,17,10],[x+4,20,11],'petrol').b([x+12,17,10],[x+14,20,11],'petrol')
 # Physiotherapy table with segmented headrest.
 m=new('camilla_fisio','Estadio | Camilla fisioterapia 2x1','Interiores','Sterile padded treatment table; access along both long sides, no medical functionality','both-long-sides')
 for x in (3,27):
  m.b([x,0,4],[x+2,7.5,12],'steel').b([x-1,0,2],[x+3,1,14],'graphite')
 m.b([2,5,6],[30,7.5,10],'steel').b([1,7.5,2],[31,8.5,14],'graphite')
 m.b([2,8.5,2],[9,11,14],'petrol').b([9.5,8.5,2],[24,10.2,14],'navy').b([24.5,8.5,2],[30,10.2,14],'navy')
 m.b([3.5,11,5],[7.5,11.4,11],'cream')
 # Hydrotherapy tub 2x2 with visible mock water; decorative, no fluid mechanics.
 m=new('crioterapia','Estadio | Vaso crioterapia 2x2','Interiores','Original hydrotherapy vessel visual; no live water/temperature simulation','front-service')
 m.b([1,0,1],[31,2,31],'graphite')
 for a,b in [([1,2,1],[31,12,4]),([1,2,28],[31,12,31]),([1,2,4],[4,12,28]),([28,2,4],[31,12,28])]:m.b(a,b,'porcelain')
 m.b([4,7,4],[28,7.5,28],'water').b([2,12,2],[30,12.8,4],'chrome').b([2,12,28],[30,12.8,30],'chrome')
 m.b([2,12,4],[4,12.8,28],'chrome').b([28,12,4],[30,12.8,28],'chrome')
 m.b([23,10,0],[29,14,2],'navy').b([24,11,0],[28,13,.4],'screen')
 # Trophy vitrine: open/clear-frame construction, no opaque fake glass hiding trophy.
 m=new('vitrina_trofeos','Estadio | Vitrina trofeos doble 2x1','04 Arte','Two original geometric cups on enclosed-frame display plinth; front unobstructed')
 m.b([0,0,1],[32,5,15],'navy').b([0,5,1],[32,6,15],'wood')
 for x in (0,15,31):
  m.b([x,6,1],[x+1,30,2],'steel').b([x,6,14],[x+1,30,15],'steel')
 m.b([0,29,1],[32,31,15],'graphite').b([0,7,14],[32,29,15],'petrol')
 for x,h in ((8,20),(24,17)):
  m.b([x-3,6,5],[x+3,8,11],'graphite').b([x-1,8,7],[x+1,12,9],'gold')
  m.b([x-3,12,5],[x+3,h,11],'gold').b([x-5,h-3,6],[x-3,h,10],'gold').b([x+3,h-3,6],[x+5,h,10],'gold')
  m.b([x-3,h,5],[x+3,h+.8,11],'cream')
 # Sports shirt display; open presentation face + framed backboard.
 m=new('vitrina_camisetas','Estadio | Vitrina camisetas doble 2x1','04 Arte','Two generic original jerseys, no real club logo; front north')
 m.b([0,0,2],[32,5,15],'navy').b([0,5,14],[32,30,16],'graphite')
 for x,t in ((0,'navy'),(16,'amber')):
  m.b([x+1,5,2],[x+2,30,4],'steel').b([x+14,5,2],[x+15,30,4],'steel')
  m.b([x+2,28,2],[x+14,30,4],'steel')
  m.b([x+5,10,11],[x+11,22,12],t).b([x+2,18,11],[x+5,24,12],t).b([x+11,18,11],[x+14,24,12],t)
  m.b([x+6,21,10.8],[x+10,22,11],'cream').b([x+7,14,10.7],[x+9,16,11],'cream')
 # Team bench and VIP chair style with integrated padded back/armrests. No live seat claim.
 def seats(m,n):
  m.b([0,0,2],[16*n,2,15],'graphite')
  for x in range(0,n*16,16):
   for lx in (2,12):m.b([x+lx,2,3],[x+lx+2,7,5],'steel')
   m.b([x+2,7,2],[x+14,9.5,12],'navy').b([x+2,8,11],[x+14,22,15],'navy')
   m.b([x+3,20,10.7],[x+13,21.2,11],'amber')
   m.b([x+1,9,3],[x+3,12,13],'graphite').b([x+13,9,3],[x+15,12,13],'graphite')
 seats(new('banquillo_2','Estadio | Banquillo doble premium 2x1','01 Asientos','Two original team bench seats; physical shelter supplied by architecture, visual only'),2)
 seats(new('asiento_tecnico','Estadio | Butaca tecnica premium','01 Asientos','Original team/VIP accent seat; visual only until a compatible seating interaction'),1)
 # Press integrated two work seats and tabletop with microphones; one root.
 m=new('prensa_puesto','Estadio | Puesto prensa doble 2x2','Sociedad','Two chairs integrated behind table, operator faces north; actual microphones/network not simulated')
 m.b([0,0,2],[2,13,12],'steel').b([30,0,2],[32,13,12],'steel')
 m.b([0,13,0],[32,15,14],'wood').b([0,4,0],[32,12,2],'navy')
 for x in (4,20):
  m.b([x,15,6],[x+4,15.8,10],'graphite').b([x+1,15.8,7],[x+2,19,8],'steel').b([x+1,18.5,5],[x+5,20,7],'graphite')
 for x in (2,18):
  m.b([x,0,20],[x+12,2,30],'graphite').b([x+2,2,22],[x+4,7,24],'steel').b([x+8,2,22],[x+10,7,24],'steel')
  m.b([x,7,19],[x+12,9,30],'petrol').b([x,9,28],[x+12,20,31],'petrol')
 # Press podium with original mic.
 m=new('prensa_atril','Estadio | Atril de prensa','Sociedad','Microphone stand / podium visual, front audience-facing north')
 m.b([3,0,4],[13,2,14],'graphite').b([4,2,5],[12,18,13],'navy').b([2,18,3],[14,20,14],'wood')
 m.b([5,7,4.7],[11,13,5],'amber').b([7,20,8],[9,24,10],'steel').b([7,23,5],[11,25,8],'graphite')
 # Operations control display console and two integrated chairs, operator north-facing.
 m=new('uco_puesto','Estadio | Control operaciones doble 2x2','Sociedad','Original control-desk and two screens; visual simulation only, no live CCTV or security claim','operator-north/-z')
 m.b([0,0,2],[32,13,13],'graphite').b([0,13,1],[32,15,14],'steel')
 for x in (2,18):
  m.b([x+5,15,5],[x+9,17,7],'steel').b([x,17,3],[x+12,25,5],'navy')
  m.b([x+1,18,5],[x+11,24,5.25],'screen').b([x+2,15,10],[x+10,15.5,13],'rubber')
  m.b([x,0,21],[x+12,2,31],'graphite').b([x+2,2,23],[x+4,7,25],'steel').b([x+8,2,23],[x+10,7,25],'steel')
  m.b([x,7,19],[x+12,9,31],'navy').b([x,9,29],[x+12,22,32],'navy')
 return out
def render_preview(path,models):
 W,H=1200,1060;im=Image.new('RGB',(W,H),'#26313e');d=ImageDraw.Draw(im)
 try:font=ImageFont.truetype('DejaVuSans.ttf',14);title=ImageFont.truetype('DejaVuSans.ttf',24)
 except OSError:font=title=ImageFont.load_default()
 d.text((20,10),'NEKOMC STADIUM / original interior modules - synthetic geometry',font=title,fill='#eee9d9')
 for j,m in enumerate(models):
  col=j%4;row=j//4;x0=col*300+12;y0=row*250+55;d.rounded_rectangle((x0,y0,x0+280,y0+235),8,fill='#384653',outline='#617381')
  bounds=m.bounds()[1];scale=min(4.0,170/(bounds[0]+bounds[2]*.45),155/max(16,bounds[1]))
  ox=x0+35;oy=y0+185
  def xy(x,y,z):return (ox+x*scale+z*scale*.43,oy-z*scale*.30-y*scale*.92)
  # Painter sort by depth (far back first), then lower elements before upper.
  E=sorted(m.E,key=lambda e:(-sum([e['from'][2],e['to'][2]])/2,e['from'][1]))
  for e in E:
   a,b=e['from'],e['to'];x,y,z=a;X,Y,Z=b;c=PAL[next(iter(e['faces'].values()))['texture'][1:]]
   d.polygon([xy(x,y,z),xy(X,y,z),xy(X,Y,z),xy(x,Y,z)],fill=shift(c,-8),outline=shift(c,-17))
   d.polygon([xy(X,y,z),xy(X,y,Z),xy(X,Y,Z),xy(X,Y,z)],fill=shift(c,-19))
   d.polygon([xy(x,Y,z),xy(X,Y,z),xy(X,Y,Z),xy(x,Y,Z)],fill=shift(c,11),outline=shift(c,-13))
  d.text((x0+10,y0+197),m.id.replace('estadio_','').replace('_',' '),font=font,fill='#eee9d9')
  d.text((x0+10,y0+215),'W/H/D '+str(tuple(math.ceil(n/16) for n in bounds)),font=font,fill='#d1dae0')
 im.save(path)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--catalog',type=Path,required=True);ap.add_argument('--expected-catalog-sha256');ap.add_argument('--base',type=Path,required=True);ap.add_argument('--native',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 models=create();assert len(models)==14;assert len({m.id for m in models})==14
 overlay={R+'textures/block/stadium/interior/'+k+'.png':tex(k,v) for k,v in PAL.items()}
 checks=[]
 for m in models:
  j=m.j();bounds=m.bounds();foot=[math.floor(bounds[0][i]/16) for i in range(3)];hi=[math.ceil(bounds[1][i]/16)-1 for i in range(3)]
  assert bounds[0][1]==0 and all(0<=n<=32 for q in bounds for n in q)
  actual=(hi[0]-foot[0]+1,hi[2]-foot[2]+1,hi[1]+1);assert 1<=math.prod(actual)<=128
  for t in j['textures'].values():assert R+'textures/'+t.split(':',1)[1]+'.png' in overlay
  for e in j['elements']:
   for f in e['faces'].values():assert f['uv']==[0,0,16,16] and f['texture'][1:] in j['textures']
  # Footprints in every orientation exactly match rectangular conservative adapter bounds.
  for r in range(4):
   cells=set()
   for x in range(foot[0],hi[0]+1):
    for z in range(foot[2],hi[2]+1):
     xx,zz=((x,z),(-z,x),(-x,-z),(z,-x))[r]
     for y in range(hi[1]+1):cells.add((xx,y,zz))
   assert len(cells)==math.prod(actual)
  overlay[R+'models/block/stadium/interior/'+m.id+'.json']=js(j)
  overlay[R+'items/furniture/'+m.id+'.json']=js({'model':{'type':'minecraft:model','model':'nekomc:block/stadium/interior/'+m.id}})
  checks.append({'id':m.id,'bounds':bounds,'footprint_xzy':actual,'elements':len(m.E),'front':m.front,'mode':'floor','detail':m.detail,'catalogue_collision_mode':'interaction; actual physics not verified; architectural circulation uses conservative bounds'})
 # Read a local 513-row catalogue TSV or JAR; export only source rows, never a compiled plugin.
 frag='\n'.join(m.row() for m in models)+'\n'
 (a.out/'catalog-additions.tsv').write_bytes(frag.encode('utf8'))
 if zipfile.is_zipfile(a.catalog):
  with zipfile.ZipFile(a.catalog) as src:catalog=src.read('catalog.tsv')
 else:catalog=a.catalog.read_bytes()
 if a.expected_catalog_sha256:assert sha(a.catalog)==a.expected_catalog_sha256.lower()
 old_lines=catalog.decode('utf8').splitlines();old_ids={l.split('\t',1)[0] for l in old_lines if l.strip()}
 assert len(old_lines)==len(old_ids)==513 and not old_ids & {m.id for m in models}
 newcat=catalog+(b'' if catalog.endswith(b'\n') else b'\n')+frag.encode('utf8')
 (a.out/'catalog.tsv').write_bytes(newcat)
 assert newcat.startswith(catalog) and len(newcat.decode().splitlines())==527
 assert (a.out/'catalog.tsv').read_bytes()==newcat
 # Resource additions only, native state/atlas untouched, original base byte entries preserved.
 with zipfile.ZipFile(a.native) as nat,zipfile.ZipFile(a.base) as src:
  atlas=json.loads(nat.read('assets/minecraft/atlases/blocks.json'));assert any(s.get('source')=='block' and s.get('prefix')=='block/' for s in atlas['sources'])
  assert not set(overlay)&set(src.namelist()) and src.testzip() is None
  zfile=a.out/'Estadio-Interior-Overlay.zip'
  with zipfile.ZipFile(zfile,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in sorted(overlay.items()):
    info=zipfile.ZipInfo(k,(2026,12,25,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,v)
  with zipfile.ZipFile(zfile) as z:assert z.testzip() is None and all(z.read(k)==v for k,v in overlay.items())
  lab=a.out/'NekoMC-Estadio-Interior-LAB.zip'
  with zipfile.ZipFile(lab,'x',zipfile.ZIP_DEFLATED) as z:
   for i in src.infolist():z.writestr(copy.copy(i),src.read(i.filename))
   for k,v in sorted(overlay.items()):
    info=zipfile.ZipInfo(k,(2026,12,25,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,v)
  with zipfile.ZipFile(lab) as z:assert z.testzip() is None and set(z.namelist())==set(src.namelist())|set(overlay) and all(src.read(k)==z.read(k) for k in src.namelist())
 render_preview(a.out/'Vista-Modulos-Estadio.png',models)
 (a.out/'Contrato-Modulos.json').write_text(json.dumps({'carrier':'minecraft:paper','model_id':'nekomc:furniture/<id>','models':checks},indent=2),encoding='utf8')
 q={'status':'PASS_OFFLINE','models':len(models),'old_catalogue_entries':513,'new_catalogue_entries':527,'catalogue_append_only':True,'catalogue_tsv_sha256':sha(a.out/'catalog.tsv'),'original_textures':len(PAL),'namespace_additions':len(overlay),'overlay_sha256':sha(zfile),'candidate_pack_sha256':sha(lab),'base_entries_byte_identical':True,'native_changes':0,'blockstate_changes':0,'collision_profiles_modified':False,'runtime_interactions_and_collision_pending':True,'world_changes':0,'checks':checks}
 (a.out/'QA-Modulos.json').write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}))
if __name__=='__main__':main()
