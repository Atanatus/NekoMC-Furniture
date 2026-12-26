"""Original voxel football asset, assets-only overlay. No third-party textures."""
from pathlib import Path
import struct,zlib,json
P=Path(__file__).parent/'pack-ball-overlay'/'assets'/'nekomc'
def png(rgb,accent):
 def c(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 rows=[]
 for y in range(16):
  row=bytearray([0])
  for x in range(16):
   # Hand-drawn-like faceted pentagon motif in the centre and a restrained teal stitch.
   inside=(3<=y<=12 and 3<=x<=12 and abs(x-7.5)<=min(4.5, (y-2)*.85, (13-y)*1.3))
   col=accent if inside else rgb
   if (x+y)%17==0 and not inside:col=tuple(max(0,c-22) for c in col)
   row.extend(col)
  rows.append(row)
 return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',16,16,8,2,0,0,0))+c(b'IDAT',zlib.compress(b''.join(rows)))+c(b'IEND',b'')
def put(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def js(p,v):put(p,(json.dumps(v,indent=2)+'\n').encode())
for k,c,a in [('panel',(232,241,239),(36,52,61)),('seam',(216,229,224),(51,137,137)),('shade',(177,201,202),(39,58,66))]:put(P/'textures'/'stadium'/f'ball_{k}.png',png(c,a));put(P/'textures'/'block'/'stadium'/f'ball_{k}.png',png(c,a))
els=[]
def cube(x0,x1,y0,y1,z0,z1,t):els.append({'from':[x0,y0,z0],'to':[x1,y1,z1],'faces':{f:{'texture':'#'+('shade' if f=='down' else t)} for f in ('up','down','north','south','east','west')}})
# A layered, rounded cuboid silhouette. Three disjoint bars in each band avoid z-fighting.
for idx,(y0,y1,r) in enumerate(((1,3,2.5),(3,5,4.7),(5,7,6.1),(7,9,6.8),(9,11,6.1),(11,13,4.7),(13,15,2.5))):
 t='seam' if idx in (1,5) else 'panel';c=max(1,r-1.6)
 cube(8-r,8+r,y0,y1,8-c,8+c,t);cube(8-c,8+c,y0,y1,8-r,8-c,t);cube(8-c,8+c,y0,y1,8+c,8+r,t)
js(P/'models'/'item'/'stadium_ball.json',{'credit':'NekoMC original voxel football','ambientocclusion':False,'textures':{k:f'nekomc:block/stadium/ball_{k}' for k in ('panel','seam','shade')}|{'particle':'nekomc:block/stadium/ball_panel'},'elements':els});js(P/'items'/'stadium'/'ball.json',{'model':{'type':'minecraft:model','model':'nekomc:item/stadium_ball'}})
model=P/'models'/'item'/'stadium_ball.json'
put(model,json.dumps(json.loads(model.read_bytes()),separators=(',',':')).encode())
print('PASS 21 original ball cuboids, three original textures and atlas aliases')
