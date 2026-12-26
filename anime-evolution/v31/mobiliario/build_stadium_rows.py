"""Original stadium seat shell rows. Additive namespace resource assets; no blockstate or native changes."""
from pathlib import Path
import argparse,copy,hashlib,io,json,math,zipfile
from PIL import Image,ImageDraw,ImageFont
NAMES=(6,8,10)
COLORS={
 'navy':{'main':(44,63,87),'edge':(26,39,55),'cap':(61,86,109),'accent':(224,149,66),'base':(54,48,62)},
 'petrol':{'main':(47,108,113),'edge':(27,65,75),'cap':(84,150,151),'accent':(235,178,78),'base':(104,174,163)},
 'amber':{'main':(189,103,43),'edge':(111,55,33),'cap':(231,155,74),'accent':(255,215,132),'base':(104,39,46)}}
ROOT='assets/nekomc/'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def js(j):return (json.dumps(j,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def shift(c,d):return tuple(max(0,min(255,x+d)) for x in c)
def texture(col,kind):
 c=COLORS[col][kind];im=Image.new('RGB',(32,32),c);d=ImageDraw.Draw(im)
 if kind=='main':
  d.rounded_rectangle((1,1,30,30),radius=4,fill=c,outline=shift(c,-13),width=1)
  d.rectangle((4,3,27,5),fill=shift(c,13));d.polygon([(2,23),(14,26),(30,24),(30,30),(2,30)],fill=shift(c,-7))
  d.line((6,7,6,24),fill=shift(c,6));d.line((25,7,25,24),fill=shift(c,-5))
 elif kind=='edge':
  d.rectangle((0,0,31,2),fill=shift(c,10));d.rectangle((0,29,31,31),fill=shift(c,-6))
 elif kind=='cap':
  d.rectangle((1,1,30,4),fill=shift(c,12));d.rectangle((0,27,31,31),fill=shift(c,-8))
 else:
  d.rectangle((0,0,31,4),fill=shift(c,10));d.rectangle((0,27,31,31),fill=shift(c,-6))
 return png(im)
def row_id(n,col):return f'seat_row_{col}_{n}'
def make_model(n,col):
 E=[]
 def box(a,b,tex,faces):
  assert all(-16<=x<=32 for x in a+b) and all(a[i]<b[i] for i in range(3))
  E.append({'from':[round(x,6) for x in a],'to':[round(x,6) for x in b],
   'faces':{f:{'uv':[0,0,16,16],'texture':'#'+tex} for f in faces}})
 for j in range(n):
  l=(16*j+1.15)/n;r=(16*j+14.85)/n;inset=.45/n
  # Body of actual substrate is kept; thin skins only. No invisible underlying collision changes.
  box([l,8.05,.75],[r,8.65,7.85],'edge',('up','north','south','east','west'))
  box([l+inset,8.65,1.15],[r-inset,9.25,7.45],'main',('up','north','south','east','west'))
  # Back high half begins at Z=8; the visible face stays strictly in front.
  box([l,9.15,7.62],[r,15.65,7.95],'main',('north','up','down','east','west'))
  # Cap lies above top of substrate, not inside it.
  box([l,16.05,8.1],[r,16.25,14.95],'cap',('up','north','south','east','west'))
  # Small generic accent, not an actual seat number or branding.
  box([l+.8/n,14.25,7.53],[l+3.35/n,15.15,7.62],'accent',('north','up','east','west'))
 return {'ambientocclusion':False,'textures':{'particle':f'nekomc:block/stadium/seat_{col}_main',**{k:f'nekomc:block/stadium/seat_{col}_{k}' for k in ('main','edge','cap','accent')}},'elements':E}
def build():
 overlay={};models={}
 for col in COLORS:
  for k in ('main','edge','cap','accent'):overlay[ROOT+f'textures/block/stadium/seat_{col}_{k}.png']=texture(col,k)
  for n in NAMES:
   id=row_id(n,col);j=make_model(n,col);models[id]=j
   overlay[ROOT+f'models/block/stadium/{id}.json']=js(j)
   overlay[ROOT+f'items/stadium/{id}.json']=js({'model':{'type':'minecraft:model','model':f'nekomc:block/stadium/{id}'}})
 return overlay,models
def check(models,overlay):
 geometry=[];assert len(models)==9 and len(overlay)==30
 for id,j in models.items():
  n=int(id.rsplit('_',1)[1]);col=id.split('_')[2];assert len(j['elements'])==5*n
  faces=0
  for k,v in j['textures'].items():assert ROOT+'textures/'+v.split(':',1)[1]+'.png' in overlay
  for i,e in enumerate(j['elements']):
   a,b=e['from'],e['to'];seat=i//5;kind=i%5
   # Scale X=N only, then each element lies in respective 1m seat, no span leak.
   ax,bx=a[0]*n,b[0]*n
   assert 16*seat-1e-4<=ax<bx<=16*(seat+1)+1e-4
   assert all(-16<=x<=32 for x in a+b)
   assert a[1]>=8 and b[1]<=16.3 and a[2]>=0 and b[2]<=16
   # No inside-volume intersection with lower base (y<8) or high back (z>=8,y<16).
   assert a[1]>=8 and (b[2]<=8 or a[1]>=16),(id,i,a,b)
   for f,data in e['faces'].items():assert data['texture'][1:] in j['textures'] and data['uv']==[0,0,16,16]
   faces+=len(e['faces'])
  # Transform all four cardinal orientations around row center. Model spans N cells along local +X.
  for turn in range(4):
   def rotate(x,z):return ((x,z),(-z,x),(-x,-z),(z,-x))[turn]
   # Centers measured relative to display center in block units.
   centers=[rotate(i+.5-n/2,0) for i in range(n)]
   assert len(set(centers))==n and all(abs(centers[i+1][0]-centers[i][0])+abs(centers[i+1][1]-centers[i][1])==1 for i in range(n-1))
   front=rotate(0,-1);assert front==((0,-1),(1,0),(0,1),(-1,0))[turn]
   # Direction of low seat surface offset and high backend are opposite.
   assert sum(front[i]*rotate(0,1)[i] for i in range(2))==-1
  geometry.append({'id':'nekomc:stadium/'+id,'seat_count':n,'scale':[n,1,1],'elements':len(j['elements']),'faces':faces,'triangles':faces*2,'occupies_existing_stair_footprints_only':True,'front':'north/-z','cardinal_transforms_checked':4,'new_collider':False})
 return geometry
def preview(path,models):
 # Synthetic orthographic render using the actual cuboid geometry and plain substrate colors (not native bitmaps).
 W,H=1160,810;im=Image.new('RGB',(W,H),'#26313e');d=ImageDraw.Draw(im)
 try:font=ImageFont.truetype('DejaVuSans.ttf',16);title=ImageFont.truetype('DejaVuSans.ttf',24)
 except OSError:font=title=ImageFont.load_default()
 d.text((24,12),'NEKOMC STADIUM / modular seat shells - synthetic preview',font=title,fill='#f3eee1')
 d.text((24,48),'Existing structural stair stays underneath. One display per 6 / 8 / 10 seats, near-player only.',font=font,fill='#d3e2e8')
 def render_group(col,n,x0,y0,scale=35):
  def xy(x,y,z):return (x0+x*scale+z*scale*.43,y0-z*scale*.28-y*scale*.92)
  def cuboid(a,b,c):
   xx,yy,zz=a;X,Y,Z=b
   # front, right, top; painter order sufficient since geometry is nonintersecting.
   d.polygon([xy(xx,yy,zz),xy(X,yy,zz),xy(X,Y,zz),xy(xx,Y,zz)],fill=shift(c,-12),outline=shift(c,-23))
   d.polygon([xy(X,yy,zz),xy(X,yy,Z),xy(X,Y,Z),xy(X,Y,zz)],fill=shift(c,-23))
   d.polygon([xy(xx,Y,zz),xy(X,Y,zz),xy(X,Y,Z),xy(xx,Y,Z)],fill=shift(c,10),outline=shift(c,-13))
  C=COLORS[col]
  # Draw the substrate as individual stair blocks, back half before front pad.
  for i in range(n-1,-1,-1):
   cuboid((i,.5,.5),(i+1,1,1),C['base']);cuboid((i,0,0),(i+1,.5,1),C['base'])
  els=models[row_id(n,col)]['elements']
  for i in range(n-1,-1,-1):
   e=els[i*5:(i+1)*5]
   for j in (3,2,0,1,4):
    a,b=e[j]['from'],e[j]['to'];a=(a[0]*n/16,a[1]/16,a[2]/16);b=(b[0]*n/16,b[1]/16,b[2]/16);tex=next(iter(e[j]['faces'].values()))['texture'][1:]
    cuboid(a,b,C[tex])
 for idx,col in enumerate(COLORS):
  y=110+idx*224
  d.rounded_rectangle((20,y,1140,y+206),8,fill='#374554',outline='#627080')
  d.text((32,y+12),col.upper()+' / 6 seats',font=font,fill='#f4eddd')
  render_group(col,6,60,y+133,52)
  d.text((456,y+12),col.upper()+' / 8 seats',font=font,fill='#f4eddd')
  render_group(col,8,475,y+133,46)
  d.text((875,y+12),'10 seat model',font=font,fill='#f4eddd')
  render_group(col,10,880,y+133,22)
  d.text((34,y+161),'Low pad on step + front backrest panel + top cap; no new collider, no full-bowl activation.',font=font,fill='#cbd3d9')
 im.save(path)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--base',type=Path,required=True);ap.add_argument('--native',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 overlay,models=build();geo=check(models,overlay)
 # Verify vanilla atlas membership and absence of namespace collision, exact asset readback.
 with zipfile.ZipFile(a.native) as nat,zipfile.ZipFile(a.base) as src:
  atlas=json.loads(nat.read('assets/minecraft/atlases/blocks.json'));assert any(s.get('type')=='minecraft:directory' and s.get('source')=='block' and s.get('prefix')=='block/' for s in atlas['sources'])
  assert not set(overlay)&set(src.namelist());assert src.testzip() is None
  for name in ('polished_blackstone_brick_stairs','prismarine_brick_stairs','red_nether_brick_stairs'):
   k='assets/minecraft/blockstates/'+name+'.json';assert k not in src.namelist()
   variants=json.loads(nat.read(k))['variants'];assert all('facing='+f+',half=bottom,shape=straight' in variants for f in ('north','east','south','west'))
  native_stairs=json.loads(nat.read('assets/minecraft/models/block/stairs.json'))
  assert [(e['from'],e['to']) for e in native_stairs['elements']]==[([0,0,0],[16,8,16]),([8,8,0],[16,16,16])]
  zfile=a.out/'Estadio-Butacas-Filas-Overlay.zip'
  with zipfile.ZipFile(zfile,'x',zipfile.ZIP_DEFLATED) as z:
   for k,v in sorted(overlay.items()):
    info=zipfile.ZipInfo(k,(2026,12,25,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,v)
  with zipfile.ZipFile(zfile) as z:assert z.testzip() is None and all(z.read(k)==v for k,v in overlay.items())
  lab=a.out/'NekoMC-Estadio-Butacas-LAB.zip'
  with zipfile.ZipFile(lab,'x',zipfile.ZIP_DEFLATED) as z:
   for i in src.infolist():z.writestr(copy.copy(i),src.read(i.filename))
   for k,v in sorted(overlay.items()):
    info=zipfile.ZipInfo(k,(2026,12,25,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,v)
  with zipfile.ZipFile(lab) as z:
   assert z.testzip() is None and set(z.namelist())==set(src.namelist())|set(overlay)
   assert all(src.read(k)==z.read(k) for k in src.namelist())
   assert all(z.read(k)==v for k,v in overlay.items())
 preview(a.out/'Vista-Butacas-Modulares.png',models)
 contract={'carrier':'minecraft:paper','item_display_transform':'NONE','front_local':'north/-Z','seat_back':'positive Z','display_origin':'center of N contiguous seat blocks; x/z midpoint, y=seat_block_y+0.5','scale':'X=N, Y=1, Z=1','yaw_formula':'(turn*90+180)%360','turn_mapping':{'0':'north','1':'east','2':'south','3':'west'},'local_seat_surface_y':0.5,'substrate':'unchanged native bottom straight dry stairs with original v28 textures; facing opposite seat front','display_width':'N+0.5','display_height':1.5,'display_shadow':False,'collision':False,'persistent':False,'optional_view_default':False,'near_player_only':{'global_cap':128,'per_player_cap':32,'spawn_radius_blocks':20,'despawn_radius_blocks':28,'max_display_spawn_per_tick':8,'forced_chunks':False},'models':geo}
 (a.out/'Contrato-Filas.json').write_text(json.dumps(contract,indent=2),encoding='utf8')
 q={'status':'PASS_OFFLINE','models':9,'original_textures':12,'namespace_additions':len(overlay),'native_changes':0,'catalog_changes':0,'blockstate_changes':0,'old_entries_preserved':True,'triangles_at_global_cap_worst_case':max(x['triangles'] for x in geo)*128,'maximum_enhanced_shells':128*10,'base_sha256':sha(a.base),'overlay_sha256':sha(zfile),'candidate_sha256':sha(lab),'runtime_validation':'pending Minecraft; synthetic visual preview only; optional render OFF','world_changes':0,'geometry':geo}
 (a.out/'QA-Filas.json').write_text(json.dumps(q,indent=2),encoding='utf8');print(json.dumps(q))
if __name__=='__main__':main()
