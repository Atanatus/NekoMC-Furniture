from PIL import Image,ImageDraw,ImageFont
import json,io,math,random
G=[]
def box(p,q,mat):
 assert all(-16<=l<r<=32 for l,r in zip(p,q)),(p,q)
 G.append((p,q,mat))
def b(x,y,z,X,Y,Z,c):box((x,y,z),(X,Y,Z),c)
# Minecraft item origin (8,8,8), nose +Z. Retain the proven Coupe fit envelope.
b(-4.1,3,-12.7,20.1,6.1,28.6,'under')
b(-4.8,6,-13.7,20.8,10.4,-5.1,'body')
b(-4.3,10.4,-12.9,20.3,11.65,-5.2,'body_hi')
b(-4.8,6.2,12.4,20.8,9.7,29.3,'body')
for x in (-5.58,18.05):
 X=x+3.53
 b(x,5.1,-13.1,X,9.8,-11.2,'body_low')
 b(x+.1,4.8,-2.3,X-.1,9.3,17.4,'body')
 b(x,5.1,21.5,X,9,28.7,'body_low')
 b(x-.015,4.1,-2.3,X+.015,5.25,17.4,'carbon')
 b(x-.025,4.22,2.4,X+.025,4.66,16.9,'accent')
 for z in (-8.6,20):
  b(x,8.35,z-5.0,X,9.87,z+4.65,'body_low')
  b(x+.19,9.86,z-3.85,X-.19,11.18,z+3.5,'body_hi')
  b(x+.18,7.56,z-4.9,X-.18,8.37,z-3.7,'body')
  b(x+.18,7.56,z+3.65,X-.18,8.37,z+4.71,'body')
# Bonnet and recessed vents
b(-1.75,9.6,12.55,17.75,10.98,24.9,'body_hi')
b(-2.2,9.7,24.9,18.2,10.45,28.4,'body')
b(6.7,10.99,13.2,9.3,11.11,25.9,'stripe')
for z in (16.1,17.6,19.1):
 b(2.68,10.99,z,5.85,11.12,z+.66,'carbon')
 b(10.15,10.99,z,13.32,11.12,z+.66,'carbon')
# Lower lip, main grille and vents; squared twin LED modules
b(-5.4,3.8,28.65,21.4,5.05,29.99,'carbon')
b(-4.3,5.08,29.27,20.3,5.43,29.58,'accent')
b(1.65,5.55,29.27,14.35,8.32,29.56,'grille')
for x in (2.5,4.8,7.1,9.4,11.7,13.8):
 b(x,5.69,29.53,x+.3,8.18,29.62,'under')
for x in (-4.17,14.9):
 b(x,5.72,29.26,x+5.27,7.56,29.55,'grille')
for x in (-4.3,12.85):
 b(x,8.04,29.22,x+7.45,9.65,29.67,'carbon')
 for i,w in [(0,2.7),(1,2.7)]:
  q=x+.52+i*3.1
  b(q,8.45,29.61,q+w,9.25,29.85,'led')
 b(x+6.32,8.25,29.64,x+6.90,9.47,29.83,'accent')
# Cockpit: two sides open. Stagger panels for a raked front/rear silhouette.
b(-1.9,6.28,-5.2,17.9,7.2,12.65,'interior')
b(-2.5,9.1,9.65,18.5,11.38,12.49,'carbon')
for x in (0,9.8):
 b(x,7.1,-1.7,x+6.2,8.92,5.35,'interior')
 b(x,8.9,-2.2,x+6.2,13.45,-.5,'interior')
 b(x+1.9,11.83,-2.22,x+4.3,13.98,-.49,'accent')
for x in (-5.58,21.58):
 lo=x-.032; hi=x+.032
 b(lo,6.52,5.9,hi,7.36,13.4,'stripe')
 b(lo,7.36,5.9,hi,7.94,7.42,'stripe')
 b(lo,6.04,12.12,hi,6.52,14.4,'stripe')
for i in range(5):
 y=11.37+i*1.52
 zz=11.85-i*.96
 b(-2.85,y,zz,-1.2,y+1.56,zz+1.23,'carbon')
 b(17.2,y,zz,18.85,y+1.56,zz+1.23,'carbon')
 b(-1.2,y,zz+.03,17.2,y+1.55,zz+1.15,'glass'+str(i%2))
for i in range(4):
 y=11.48+i*1.78
 zz=-8.53+i*1.47
 b(-2.75,y,zz,18.75,y+1.79,zz+1.54,'glass'+str((i+1)%2))
b(-2.92,18.85,-3.98,18.92,20.35,8.82,'carbon')
b(-1.62,20.35,-3.4,17.62,20.54,8.12,'glass0')
b(6.7,20.54,-3.37,9.3,20.66,8.08,'stripe')
for x in (-5.29,18.4):
 b(x,11.25,9.45,x+2.89,12.53,11.35,'body_hi')
# Wheels are stepped voxel octagons with machined lips and contrasting centerlocks.
for x,side in [(-5.59,-1),(17.96,1)]:
 X=x+3.63
 out=x if side<0 else X
 for z in (-8.15,19.6):
  b(x,1.3,z-3.96,X,7.74,z+3.96,'rubber')
  b(x+.025,0,z-2.85,X-.025,9.05,z+2.85,'rubber')
  b(x+.05,2.22,z-4.61,X-.05,6.68,z+4.61,'tyre')
  def hub(y,Y,zz,ZZ,l,c):
   xx=out-l if side<0 else out-.015
   XX=out+.015 if side<0 else out+l
   b(xx,y,zz,XX,Y,ZZ,c)
  hub(2.04,7.16,z-2.55,z+2.55,.105,'rim')
  hub(2.56,6.68,z-2.02,z+2.02,.16,'grille')
  hub(4.16,4.97,z-1.95,z+1.95,.22,'rim')
  hub(2.7,6.55,z-.46,z+.46,.225,'rim')
  hub(4.04,5.16,z-.65,z+.65,.28,'accent')
# Rear diffuser, LEDs, twin exhausts, one tall track wing.
b(-5.22,3.68,-14.03,21.22,5.95,-12.83,'carbon')
b(-4.86,7.04,-14.01,20.86,9.84,-13.63,'grille')
for x in (-4.1,12.15):
 b(x,7.61,-14.075,x+7.85,9.09,-13.95,'redshade')
 b(x+.28,8.17,-14.17,x+7.55,8.84,-14.01,'red')
 b(x+2,7.75,-14.185,x+5.7,8.05,-14.01,'red')
for x in (0,15):
 b(x-.56,4.3,-14.19,x+.56,5.31,-12.43,'rim')
 b(x-.26,4.57,-14.24,x+.26,5.0,-14.17,'grille')
for x in (-1.9,16.32):
 b(x,11.64,-11.62,x+1.58,17.42,-9.41,'carbon')
b(-4.63,17.39,-13.36,20.63,18.49,-8.51,'carbon')
b(-4.81,18.17,-13.48,20.81,18.58,-12.58,'stripe')
for x in (-5.21,20.02):
 b(x,16.92,-13.19,x+1.2,19.18,-8.45,'body')
assert len(G)<150
COLORS={
 'body':(19,120,213),'body_hi':(37,161,245),'body_low':(9,73,137),'stripe':(232,252,86),'accent':(74,247,224),
 'under':(24,28,40),'carbon':(34,40,59),'interior':(38,40,56),'glass0':(50,87,122),'glass1':(51,92,130),
 'grille':(18,23,37),'led':(221,252,255),'rubber':(27,30,39),'tyre':(37,41,49),'rim':(171,183,198),
 'red':(255,66,100),'redshade':(136,30,60)
}
VAR=[
 ('jdm_kairo_cobalto','Kairo RS · Azul eléctrico',{}),
 ('jdm_kairo_lima','Kairo RS · Lima ácido',{'body':(119,185,26),'body_hi':(174,227,49),'body_low':(64,106,17),'stripe':(36,39,59),'accent':(240,239,166)}),
 ('jdm_kairo_fucsia','Kairo RS · Fucsia neón',{'body':(221,30,120),'body_hi':(250,61,154),'body_low':(145,16,85),'stripe':(68,239,245),'accent':(174,132,255)})
]
def aspng(im):
 q=io.BytesIO();im.save(q,format='PNG');return q.getvalue()
def diffuse(c,g):return tuple(max(0,min(255,round(x*g))) for x in c)
def look(col,x,y,color,rng):
 s=1+(rng.random()-.5)*.043
 if col=='carbon':s*=1.08 if (x+y)%4<2 else .96
 if col=='glass0' or col=='glass1':s*=.91+y*.018+(0.075 if x==y else 0)
 if col.startswith('body'):s*=.95+y*.012
 return diffuse(color,s)
def car_assets():
 out={}
 for id,name,alt in VAR:
  colors=COLORS|alt
  im=Image.new('RGB',(64,64)); rr=random.Random(938)
  for i,(k,c) in enumerate(colors.items()):
   for y in range(8):
    for x in range(8):im.putpixel((i%8*8+x,i//8*8+y),look(k,x,y,c,rr))
  out[f'assets/nekomc/textures/block/kairo/{id}.png']=aspng(im)
  elem=[]
  for p,q,k in G:
   i=list(colors).index(k);u,v=i%8*2,i//8*2
   elem.append({'from':p,'to':q,'faces':{f:{'texture':'#livery','uv':[u+.035,v+.035,u+1.965,v+1.965]} for f in ('up','down','east','west','north','south')}})
   if k in ('led','red'):
    elem[-1]['light_emission']=15
    elem[-1]['shade']=False
  assert sum(e.get('light_emission')==15 for e in elem)==8
  car={'ambientocclusion':True,'textures':{'particle':f'nekomc:block/kairo/{id}','livery':f'nekomc:block/kairo/{id}'},'elements':elem,
       'display':{'gui':{'rotation':[20,145,0],'scale':[.34]*3,'translation':[0,-.8,0]},
       'ground':{'translation':[0,2,0],'scale':[.23]*3},'firstperson_righthand':{'scale':[.25]*3},'firstperson_lefthand':{'scale':[.25]*3},
       'thirdperson_righthand':{'scale':[.22]*3},'thirdperson_lefthand':{'scale':[.22]*3},'fixed':{'scale':[.33]*3}}}
  out[f'assets/nekomc/models/block/kairo/{id}.json']=json.dumps(car,separators=(',',':')).encode()
  out[f'assets/nekomc/items/furniture/{id}.json']=json.dumps({'model':{'type':'minecraft:model','model':f'nekomc:block/kairo/{id}'}}).encode()
 return out
def render():
 W,H=1380,810; im=Image.new('RGB',(W,H),'#111621'); d=ImageDraw.Draw(im)
 f=lambda s,b=False:ImageFont.truetype(r'C:\Windows\Fonts\segoeui'+('b' if b else '')+'.ttf',s)
 d.text((34,20),'NEKOMC  /  GARAJE',font=f(20,True),fill='#5ee5e4')
 d.text((29,47),'Kairo RS',font=f(63,True),fill='#f1f5ff')
 d.text((34,132),'Widebody JDM · Doble LED · Alerón de pista',font=f(22),fill='#aeb8d0')
 def vehicle(X,Y,width,height,colors,ang,scale):
  # Orthographic rasterization with a z-buffer; render the actual cuboids in the pack.
  tex=Image.new('RGBA',(width,height)); pix=tex.load(); dep=[-1e9]*(width*height)
  az,el=ang,.38
  def view(p):
   x,y,z=p[0]-8,p[1],p[2]-8
   h=x*math.sin(az)+z*math.cos(az)
   return (width*.5+scale*(x*math.cos(az)-z*math.sin(az)),
           height*.68-scale*(y*math.cos(el)-h*math.sin(el)),
           h*math.cos(el)+y*math.sin(el))
  def poly(v,r):
   p,a,_,b=v
   ax,ay,az=[a[i]-p[i] for i in range(3)];bx,by,bz=[b[i]-p[i] for i in range(3)]
   den=ax*by-ay*bx
   if abs(den)<1e-8:return
   for yy in range(max(0,math.floor(min(i[1] for i in v))),min(height,math.ceil(max(i[1] for i in v)))):
    for xx in range(max(0,math.floor(min(i[0] for i in v))),min(width,math.ceil(max(i[0] for i in v)))):
     dx,dy=xx+.5-p[0],yy+.5-p[1]
     s,t=(dx*by-dy*bx)/den,(ax*dy-ay*dx)/den
     if 0<=s<=1 and 0<=t<=1:
      z=p[2]+s*az+t*bz;ix=yy*width+xx
      if dep[ix]<z:
       dep[ix]=z
       pix[xx,yy]=r+(255,)
  for p,q,m in G:
   x,y,z=p;X2,Y2,Z2=q
   sides=[
    ([(x,Y2,z),(X2,Y2,z),(X2,Y2,Z2),(x,Y2,Z2)],1.13),
    ([(X2,y,z),(X2,y,Z2),(X2,Y2,Z2),(X2,Y2,z)],.82) if math.sin(az)>0 else ([(x,y,z),(x,y,Z2),(x,Y2,Z2),(x,Y2,z)],.81),
    ([(x,y,Z2),(X2,y,Z2),(X2,Y2,Z2),(x,Y2,Z2)],.99) if math.cos(az)>0 else ([(x,y,z),(X2,y,z),(X2,Y2,z),(x,Y2,z)],.94)
   ]
   for v,k in sides:poly([view(p) for p in v],diffuse(colors[m],k))
  d.ellipse((X+width*.24,Y+height*.65,X+width*.78,Y+height*.96),fill='#141b2a')
  im.paste(tex,(X,Y),tex)
 d.rounded_rectangle((24,175,1356,474),radius=13,fill='#1d2535',outline='#34415b')
 vehicle(95,183,550,265,COLORS,.92,8.7)
 vehicle(724,183,550,265,COLORS,2.21,8.7)
 for i,(id,name,alt) in enumerate(VAR):
  x=24+i*449
  d.rounded_rectangle((x,491,x+434,781),radius=12,fill='#1d2535',outline='#34415b')
  d.text((x+15,507),name.split(' · ')[1],font=f(23,True),fill=alt.get('body_hi',COLORS['body_hi']))
  vehicle(x+10,540,410,220,COLORS|alt,.9,6.6)
 return im
from pathlib import Path
import math,json,zipfile,hashlib,subprocess,re,shutil,difflib
R=Path(__file__).parent
D=Path.home()/'Downloads'; S=D/'NekoMC-Paper'
LIVE=S/'plugins/NekoMCCatalog.jar'
OLDJAR='b9ae51a895d914155685766be3e8895c836f65db1ea235f13fd300d0bc251862'
OLD_SHA='dcb183894a468a0d56533bdbe29bebf7869bbaf0'
BASE=D/'NekoMC-Paseo-Feria-Update/NekoMC-Furniture-Paseo-Feria-dcb183894a46.zip'
JDK=Path(r'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot\bin')
A=D/'NekoMC-Arsenal-Update'; P=D/'NekoMC-Plantas-Update'
def h(p,kind='sha256'):return hashlib.new(kind,p.read_bytes()).hexdigest()
assert h(LIVE)==OLDJAR
assert h(BASE,'sha1')==OLD_SHA
assert 'resource-pack-sha1='+OLD_SHA in (S/'server.properties').read_text(encoding='utf-8')
def modify(src, pairs):
 p=src.read_text(encoding='utf-8-sig')
 old=p
 for a,b,n in pairs:
  assert p.count(a)==n,(a,p.count(a))
  p=p.replace(a,b)
 q=R/src.name
 q.write_text(p,encoding='utf-8')
 return ''.join(difflib.unified_diff(old.splitlines(keepends=True),p.splitlines(keepends=True),fromfile='a/'+src.name,tofile='b/'+src.name))
motor=modify(A/'CoupeDynamics.java', [
 ('    static final int REVERSE_DELAY=7;', '    static final double MAX_FORWARD_RS=.72;\n    static final int REVERSE_DELAY=7;',1),
 ('        double v=state.speed();\n        boolean accelerating=', '''        return drive(state,w,s,reverseHold,false);
    }
    static Drive drive(Drive state,boolean w,boolean s,int reverseHold,boolean rs) {
        double v=state.speed();
        boolean accelerating=''',1),
 ('            target=MAX_FORWARD;\n            desired=.004+.018*Math.min(1,(target-v)/.19);\n            jerk=.0034;', '''            target=rs?MAX_FORWARD_RS:MAX_FORWARD;
            desired=rs?(.006+.023*Math.min(1,(target-v)/.24)):(.004+.018*Math.min(1,(target-v)/.19));
            jerk=rs?.0048:.0034;''',1),
 ('            desired=-Math.copySign(w||s?.065:.013,v);\n            jerk=w||s?.021:.008;',
  '            desired=-Math.copySign(w||s?(rs?.080:.065):(rs?.015:.013),v);\n            jerk=w||s?(rs?.025:.021):.008;',1),
 ('        double v=state.speed();\n        if(v==0)return STOPPED;\n        double strength=drifting?.019:.081;', '''        return handbrake(state,drifting,false);
    }
    static Drive handbrake(Drive state,boolean drifting,boolean rs){
        double v=state.speed();
        if(v==0)return STOPPED;
        double strength=drifting?(rs?.024:.019):(rs?.105:.081);''',1)])
engine=modify(A/'CoupeEngine.java', [
 ('    static final String ID="puerto_coupe";','''    static final String ID="puerto_coupe";
    private static final Set<String> RS=Set.of("jdm_kairo_cobalto","jdm_kairo_lima","jdm_kairo_fucsia");
    static boolean vehicleId(String id){return ID.equals(id)||sportId(id);}
    static boolean sportId(String id){return id!=null&&RS.contains(id);}''',1),
 ('    private final NamespacedKey kind,link;','    private final NamespacedKey kind,link,variant;',1),
 ('        final ItemDisplay body;\n','        final ItemDisplay body;\n        final boolean rs;\n',1),
 ('Car(ItemDisplay body){this.body=body;', 'Car(ItemDisplay body,boolean rs){this.body=body;this.rs=rs;',1),
 ('link=new NamespacedKey(plugin,"neko_coupe_link");','link=new NamespacedKey(plugin,"neko_coupe_link");variant=new NamespacedKey(plugin,"neko_coupe_variant");',1),
 ('    private void register(ItemDisplay d){','    private boolean rs(ItemDisplay d){return sportId(d.getPersistentDataContainer().get(variant,PersistentDataType.STRING));}\n    private void register(ItemDisplay d){',1),
 ('new Car(d)','new Car(d,rs(d))',2),
 ('    void place(Player p,Block floor,ItemStack held){\n        if(!p.hasPermission("nekomc.catalog"))return;',
  '''    void place(Player p,Block floor,ItemStack held,String variantId){
        if(!p.hasPermission("nekomc.catalog")||!vehicleId(variantId))return;''',1),
 ('            body=base.getWorld().spawn(where,ItemDisplay.class,b->{\n',
  '''            body=base.getWorld().spawn(where,ItemDisplay.class,b->{
                if(sportId(variantId))b.getPersistentDataContainer().set(variant,PersistentDataType.STRING,variantId);
''',1),
 ('Car c=new Car(body);','Car c=new Car(body,sportId(variantId));',1),
 ('El coupé necesita una superficie plana y un espacio libre de unos 3 × 4 bloques.','El coche necesita suelo plano y unos 3 × 4 bloques libres.',1),
 ('No se pudo colocar el coupé.','No se pudo colocar el coche.',1),
 ('CoupeDynamics.handbrake(c.drive,drifting):CoupeDynamics.drive(c.drive,w,s,c.reverseHold)','CoupeDynamics.handbrake(c.drive,drifting,c.rs):CoupeDynamics.drive(c.drive,w,s,c.reverseHold,c.rs)',1),
 ('            c.steering=drifting?CoupeDynamics.driftSteering(c.steering,distance,right):CoupeDynamics.steering(c.steering,distance,left,right);',
  '''            double handlingSpeed=c.rs&&distance>0?distance*CoupeDynamics.MAX_FORWARD/CoupeDynamics.MAX_FORWARD_RS:distance;
            c.steering=drifting?CoupeDynamics.driftSteering(c.steering,handlingSpeed,right):CoupeDynamics.steering(c.steering,handlingSpeed,left,right);''',1)])
menu=modify(P/'Furniture.java', [
 ('CoupeEngine.ID.equals(s.id())','CoupeEngine.vehicleId(s.id())',2),
 ('CoupeEngine.ID.equals(spec.id())','CoupeEngine.vehicleId(spec.id())',1),
 ('Component.text("Coupé biplaza · solo en llano")','Component.text(CoupeEngine.sportId(s.id())?"Kairo RS · JDM biplaza · solo en llano":"Coupé biplaza · solo en llano")',1),
 ('Coloca el coupé sobre una superficie horizontal.','Coloca el coche sobre una superficie horizontal.',1),
 ('coupes.place(e.getPlayer(),clicked,e.getItem());','coupes.place(e.getPlayer(),clicked,e.getItem(),s.id());',1)])
shutil.copy2(A/'CoupeDynamicsTest.java',R)
patch=menu+engine+motor
(R/'Kairo-RS.diff').write_text(patch,encoding='utf-8',newline='\n')
cp=';'.join(str(p).replace('\\','/') for p in [LIVE,S/'versions/26.4/paper-26.4.jar',*sorted((S/'libraries').rglob('*.jar'))])
classes=R/'classes';classes.mkdir(exist_ok=True)
args='-proc:none\n-encoding UTF-8\n--release 25\n-classpath "'+cp+'"\n-d classes\nFurniture.java\nCoupeEngine.java\nCoupeDynamics.java\nCoupeDynamicsTest.java\nKairoTest.java\n'
(R/'javac.args').write_text(args,encoding='ascii')
subprocess.run([str(JDK/'javac.exe'),'@javac.args'],cwd=R,check=True)
for test in ('CoupeDynamicsTest','KairoTest'):
 subprocess.run([str(JDK/'java.exe'),'-cp','classes','nekomc.furniture.'+test],cwd=R,check=True)
new=car_assets()
render().save(R/'Vista-Kairo-RS.png')
with zipfile.ZipFile(BASE) as old,zipfile.ZipFile(R/'pack.zip','w',zipfile.ZIP_DEFLATED) as out:
 assert not (set(old.namelist())&new.keys())
 for n in old.namelist():out.writestr(n,old.read(n))
 for n,b in new.items():out.writestr(n,b)
name='NekoMC-Furniture-Kairo-RS-'+h(R/'pack.zip','sha1')[:12]+'.zip'
pack=R/name
(R/'pack.zip').replace(pack)
def changed(n):
 return n.endswith('.class') and n.startswith(('nekomc/furniture/Furniture','nekomc/furniture/CoupeEngine','nekomc/furniture/CoupeDynamics'))
rows=['\t'.join([id,n,'Ciudad','floor','0','0','0','16','16','16','0','0']) for id,n,_ in VAR]
jar=R/'NekoMCCatalog.jar'
with zipfile.ZipFile(LIVE) as before, zipfile.ZipFile(jar,'w',zipfile.ZIP_DEFLATED) as out:
 assert set(before.read('catalog.tsv').decode().splitlines()).isdisjoint(rows)
 for n in before.namelist():
  if changed(n):continue
  b=before.read(n)
  if n=='catalog.tsv':b=b.rstrip(b'\r\n')+b'\n'+('\n'.join(rows)+'\n').encode()
  if n=='collision.tsv':b=b.rstrip(b'\r\n')+b'\n'+(''.join(id+'\tinteraction\t\n' for id,_,_ in VAR)).encode()
  if n=='plugin.yml':
   assert b"version: '3.0-beta7'" in b
   b=b.replace(b"version: '3.0-beta7'",b"version: '3.0-beta8'")
  out.writestr(n,b)
 for p in (classes/'nekomc/furniture').glob('*.class'):
  n=p.relative_to(classes).as_posix()
  if changed(n) and not n.endswith('Test.class'):out.write(p,n)
with zipfile.ZipFile(LIVE) as before,zipfile.ZipFile(jar) as after,zipfile.ZipFile(BASE) as base,zipfile.ZipFile(pack) as rp:
 assert not rp.testzip() and not after.testzip()
 assert set(before.namelist())<=set(after.namelist())
 assert all(before.read(n)==after.read(n) for n in before.namelist() if n not in ('catalog.tsv','plugin.yml','collision.tsv') and not changed(n))
 assert all(base.read(n)==rp.read(n) for n in base.namelist())
 assert all(p.split('\t')[0] in {v[0] for v in VAR} for p in after.read('catalog.tsv').decode().splitlines()[-3:])
 assert all('assets/nekomc/items/furniture/'+k+'.json' in rp.namelist() for k,_,_ in VAR)
 assert not any(n.endswith('Test.class') for n in after.namelist())
(R/'hashes.json').write_text(json.dumps({'packName':name,'sha1':h(pack,'sha1'),'pack':h(pack),'jar':h(jar),'oldSha1':OLD_SHA,'oldJar':OLDJAR,'publicPath':'kairo-rs/'+name}),encoding='utf-8')
print('PASS: 3 distinct item models and catalog IDs; prior JAR resources and prior pack unchanged outside vehicle integration.')
print(name)
