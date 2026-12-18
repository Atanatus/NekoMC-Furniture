from pathlib import Path
import math, json, zipfile, hashlib, subprocess, re, random, io
from PIL import Image, ImageDraw, ImageFont
D=Path.home()/'Downloads'; ROOT=Path(__file__).parent
SERVER=D/'NekoMC-Paper'; LIVE=SERVER/'plugins/NekoMCCatalog.jar'
JDK=Path(r'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot\bin')
BASENAME='NekoMC-Furniture-Marcos-Foco-cd80c59f25c4.zip'
BASE=D/'NekoMC-Trampillas-Foco-Update'/BASENAME
SOURCE=D/'NekoMC-Arsenal-Update/Furniture.java'
oldhash='8dcb940120bad168489ec8cd12d43b9b50ea03d5aa13394cc84906beed5fb897'
assert hashlib.sha256(LIVE.read_bytes()).hexdigest()==oldhash
assert hashlib.sha1(BASE.read_bytes()).hexdigest()=='cd80c59f25c410afdf77555f25b0057e3a4ebf7d'
def u(s): return s.encode('utf-8')
def js(v): return u(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def sha(p,kind='sha256'): return hashlib.new(kind,p.read_bytes()).hexdigest()
palette={
 'bark':(102,68,44),'ridge':(134,94,58),'pale':(180,147,90),'soil':(67,51,37),
 'green':(56,112,54),'tip':(103,152,67),'shade':(34,76,45),'lime':(133,167,73),
 'jade':(48,111,85),'teal':(36,86,74),'sage':(111,146,124),'silver':(165,186,153),
 'white':(228,223,205),'black':(46,50,53),'gold':(184,137,63),'terra':(158,90,64),
 'cream':(248,237,192),'petal':(225,154,181),'red':(180,50,69),'orange':(236,120,52),
 'violet':(144,100,191),'purple':(89,56,131),'pink':(233,114,148),'yellow':(249,183,66),
 'wood':(119,87,64),'stone':(178,171,154),'mint':(102,169,116),'coral':(225,83,78)}
K=list(palette)
tex=Image.new('RGB',(64,64)); rng=random.Random(9217)
def rgb(k,s=1):return tuple(max(0,min(255,round(v*s))) for v in palette[k])
for i,k in enumerate(K):
 for x in range(8):
  for y in range(8):
   wave=(3 if x%3==0 else -2) if k in ('bark','ridge','pale','wood') else 0
   tex.putpixel((i%8*8+x,i//8*8+y),tuple(max(0,min(255,c+rng.randrange(-4,5)+wave)) for c in palette[k]))
texbuf=io.BytesIO(); tex.save(texbuf,format='PNG')
items=[]
def obj(key,name,group,fn,surface=False,scale=1,base=0):
 g=[]
 def box(x,y,z,X,Y,Z,color):
  assert x<X and y<Y and z<Z
  g.append((x,y,z,X,Y,Z,color))
 fn(box)
 assert len(g)<145
 h=max(e[4] for e in g); w=max(max(abs(e[0]),abs(e[2]),abs(e[3]),abs(e[5])) for e in g)*2
 assert min(e[1] for e in g)==0
 s=max(scale,h/31.5,w/46)
 items.append(dict(id='bot_'+key,name=name,group=group,g=g,h=h,w=w,s=s,surf=surface,base=base))
def pot(b,r,h,col,trim=None,rect=None):
 z=rect or r
 b(-r*.76,0,-z*.76,r*.76,1,z*.76,trim or col)
 b(-r*.89,1,-z*.89,r*.89,h*.55,z*.89,col)
 b(-r,h*.55,-z,r,h-.6,z,col)
 b(-r-.25,h-.65,-z-.25,r+.25,h,z+.25,trim or col)
 b(-r+.6,h,-z+.6,r-.6,h+.13,z-.6,'soil')
def path(b, x,y,z, ang,L,width,dy,col,steps=6, arch=4,taper=1):
 dx,dz=math.cos(ang),math.sin(ang)
 for i in range(steps):
  a=i/steps; t=(i+1)/steps
  X=x+dx*L*a; Z=z+dz*L*a; XX=x+dx*L*t; ZZ=z+dz*L*t
  Y=y+dy*a+math.sin(math.pi*a)*arch
  W=width*(.32+.68*math.sin(math.pi*(i+.4)/(steps+.35)))*(1-.18*a*taper)
  # Rectangular horizontal cross sections; stepped facets at the tips.
  bx=max(.32,abs(dz)*W); bz=max(.32,abs(dx)*W)
  nextY=y+dy*t+math.sin(math.pi*t)*arch
  low=min(Y,nextY)+i*.017
  high=max(Y,nextY)+i*.017+max(.48,width*.23)
  b(min(X,XX)-bx,low,min(Z,ZZ)-bz,max(X,XX)+bx,high,max(Z,ZZ)+bz,col if i<steps-1 else ('tip' if col=='green' else col))
def palm(h,width,trunk,n,col='green',lean=0,potted=None,fan=False):
 def f(b):
  y=0
  if potted:
   pot(b,6.1,10,*potted); y=10
  crown=h-7 if h>40 else h-5
  def off(q):return lean*q*q
  num=max(5,int((crown-y)/4))
  for i in range(num):
   t=i/num; v=(i+1)/num
   Y=y+(crown-y)*t; YY=y+(crown-y)*v; x=off(t); r=trunk*(1-.37*t)
   b(x-r,Y,-r,x+r,YY,r,'bark' if fan else 'ridge')
   if i%2==0 or trunk>3:
    b(x-r-.18,YY-1,-r-.18,x+r+.18,YY-.4,r+.18,'pale' if not fan else 'ridge')
  for j in range(n):
   a=math.tau*j/n+.19; Y=crown+((j*7)%4)*.36
   path(b,lean,Y,0,a,width*(.82+.15*math.sin(j*2.7)),width*(.135 if fan else .11),-width*(.22 if fan else .36),[col,'shade',col,'tip'][j%4],5,arch=4.8 if fan else 6.2)
  for j in range(3 if h>45 else 2):
   a=j*2.09+.8
   path(b,lean,crown+2,0,a,width*.43,1.8,3.8,'lime' if j==0 else col,3,arch=2.2)
  if not fan:
   for j in range(3):
    a=j*2.09; x=lean+math.cos(a)*trunk*.85;z=math.sin(a)*trunk*.85
    b(x-1,crown-4.1-j*.4,z-1,x+1,crown-1.6-j*.4,z+1,'wood')
 return f
def banana(h,withpot=False,red=False,bunch=False):
 def f(b):
  y=0
  if withpot:pot(b,6.4,8.5,'white','gold');y=8.5
  b(-2.2,y,-2.05,2.2,h-7,2.05,'jade')
  for i in range(5):
   a=i*2.399; Y=y+(h-y-6)*i/5
   x=math.cos(a)*1.6;z=math.sin(a)*1.6
   b(x-.65,Y,z-.65,x+.65,min(h-5,Y+9),z+.65,['sage','green','ridge'][i%3])
  for i in range(7):
   path(b,0,h-11+(i%3)*1.5,0,i*2.399,(h-y)*(.24+.025*(i%3)),3.5+(i%3)*.75,-(i%4)*1.7,'teal' if red and i%2 else ['jade','green','tip'][i%3],5,5)
  path(b,0,h-10,0,.7,6,1.55,7,'mint',4,1.8)
  if bunch:
   b(-.65,h-17,-.6,.65,h-8,.6,'shade')
   for layer in range(2):
    Y=h-14-layer*2.3
    for i in range(5):
     a=i*1.25;x=math.cos(a)*1.9;z=math.sin(a)*1.9
     b(x-.65,Y,z-.65,x+.65,Y+2,z+.65,'yellow' if not layer else 'lime')
  if red:b(-1.65,h-17,1,1.65,h-13,3.8,'coral')
 return f
def shrub(h,r,style,potted=None):
 def f(b):
  y=0
  if potted:pot(b,*potted);y=potted[1]
  else:b(-1,0,-1,1,2,1,'bark')
  b(-.72,y,-.72,.72,h*.76,.72,'wood')
  if style in ('olive','ficus','box','bonsai'):
   if style=='box':
    for i,(Y,R) in enumerate([(h*.56,r*.56),(h*.63,r*.87),(h*.72,r),(h*.83,r*.84),(h*.94,r*.48)]):
     b(-R,Y,-R,R,min(h,Y+h*.11),R,['shade','green','jade','green','tip'][i])
   else:
    rg=random.Random({'olive':25,'ficus':39,'bonsai':48}[style]); pp=['sage','silver','teal'] if style=='olive' else ['jade','green','shade','lime']
    for i in range(12):
     ang=i*2.399; t=.37+.63*rg.random(); rr=r*t
     x,z=math.cos(ang)*rr*.74,math.sin(ang)*rr*.74
     Y=h*(.51+.31*rg.random())
     branch= max(y+.4,Y-5)
     b(min(0,x)-.41,branch,min(0,z)-.41,max(0,x)+.41,branch+.78,max(0,z)+.41,'wood')
     Q=r*(.22+.18*rg.random()); b(x-Q,Y,z-Q,x+Q,min(h-.5,Y+3.3),z+Q,pp[i%len(pp)])
     b(x-Q*.56,min(h-.45,Y+3.3),z-Q*.68,x+Q*.59,min(h,Y+4.4),z+Q*.61,pp[(i+1)%len(pp)])
  else:
   n=8 if style=='fern' else 6
   for i in range(n):
    path(b,0,y+1.6,0,i*2.399,r*(.77+.11*(i%3)),r*(.09 if style=='fern' else .23),h-y-4-(i%3)*1.65,['jade','sage','green','lime'][i%4],5,2.0)
    if style=='monstera':
     for j in (2,3):
      a=i*2.399; X=math.cos(a)*r*j*.16; Z=math.sin(a)*r*j*.16; V=y+2+(h-y-4-(i%3)*1.65)*j*.17
      for side in (-1,1):
       xx=X+side*math.sin(a)*r*.23;zz=Z-side*math.cos(a)*r*.23
       b(xx-r*.12,V+j*.04,zz-r*.13,xx+r*.12,V+.75+j*.04,zz+r*.13,'jade' if side>0 else 'green')
 return f
def bloom(kind,potted=None):
 def f(b):
  y=0
  if potted:
   pot(b,*potted);y=potted[1]
  else:b(-1.2,0,-1,1.2,.7,1,'green')
  cols={'orchid':('white','cream'),'lip':('pink','violet'),'rose':('red','petal'),'lav':('violet','purple'),'hydra':('petal','pink'),'bird':('orange','teal'),'lily':('white','yellow'),'tulip':('coral','cream'),'boug':('pink','purple'),'grass':('pale','sage'),'daisy':('white','yellow')}
  C,Q=cols[kind]
  n=7 if kind in ('lav','hydra','boug','grass','daisy') else 4
  for i in range(n):
   a=i*2.399; r=(i%3+1)*1.48; x,z=math.cos(a)*r,math.sin(a)*r
   Y=y+5+(i*7%5)*1.47+(4 if kind in ('orchid','lip','bird','grass') else 0)
   b(x-.25,y,z-.25,x+.25,Y+.16,z+.25,'jade')
   path(b,x,y+1+((i%3)*.45),z,a,3.4,1.05,1.7,'green',3,1)
   if kind in ('lav','grass'):
    for j in range(4):
     R=.83-j*.15
     v=Y+j*.7
     b(x-R,v,z-R,x+R,v+.71,z+R,C if j%2==0 else Q)
   elif kind=='bird':
    b(x-2,Y,z-.51,x+2,Y+.8,z+.51,'shade')
    for j in range(3):b(x-1.6+j*.76,Y+.7+j*.41,z-.43,x-.81+j*.76,Y+3-j*.17,z+.43,C if j!=2 else 'yellow')
    b(x-2.25,Y+1.05,z-.3,x-.48,Y+1.5,z+.3,Q)
   elif kind in ('rose','tulip'):
    r=1.28 if kind=='tulip' else 1.65
    b(x-r,Y,z-r,x+r,Y+1.54,z+r,C)
    b(x-r*.69,Y+1.55,z-r*.69,x+r*.69,Y+2,z+r*.69,Q)
    b(x-.62,Y+2.01,z-.6,x+.69,Y+2.36,z+.6,C)
   else:
    R=1.65 if kind in ('orchid','lip','lily') else 1.16
    b(x-R,Y,z-.48,x+R,Y+.52,z+.48,C)
    b(x-.5,Y+.09,z-R,x+.5,Y+.63,z+R,C)
    b(x-.44,Y+.65,z-.48,x+.53,Y+1.1,z+.47,Q)
 return f
# Palms, bananas and sculptural pieces: distinct silhouettes, not recolors of one model.
obj('palma_real','Palmera real · avenida','PALMERAS',palm(94,24,2.8,9),scale=3)
obj('palma_canaria','Palmera canaria · tronco grueso','PALMERAS',palm(60,25,5.6,10,fan=True),scale=2)
obj('palma_coco','Cocotero inclinado · paseo marítimo','PALMERAS',palm(79,24,2.4,8,col='jade',lean=12),scale=3)
obj('palma_washingtonia','Washingtonia · alta y esbelta','PALMERAS',palm(111,21,2.17,11,col='sage',fan=True),scale=4)
obj('palma_abanico','Palmera abanico · jardín bajo','PALMERAS',palm(41,17,3.65,8,col='green',fan=True),scale=1.5)
obj('palma_kentia','Kentia · macetón ónix','PALMERAS',palm(44,13,1.2,8,col='jade',potted=('black','gold')),scale=1.5,base=10)
obj('palma_areca','Areca · macetero de travertino','PALMERAS',lambda b:(pot(b,6.5,8,'stone','cream'),*[p((lambda x,y,z,X,Y,Z,c,dx=dx,dz=dz: b(x+dx,y+8,z+dz,X+dx,Y+8,Z+dz,c))) for p,dx,dz in [(palm(30,11,1.06,5,col='jade'),-3,-2),(palm(24,10,1.1,5,col='tip'),3,3),(palm(26,9,1,4,col='green'),1,-3)]]),scale=1.5,base=8)
obj('platano_huerto','Platanero · racimo dorado','JARDIN',banana(45,bunch=True),scale=1.5)
obj('platano_tropical','Platanero tropical · hojas anchas','JARDIN',banana(56),scale=2)
obj('platano_rojo','Platanera roja · maceta mármol y latón','HOTEL',banana(39,True,True),scale=1.5,base=8.5)
obj('olivo_patio','Olivo mediterráneo · suelo','JARDIN',shrub(36,13,'olive'),scale=1.5)
obj('helecho_jardin','Helecho de sombra · sin maceta','JARDIN',shrub(14,9,'fern'))
obj('monstera_jardin','Monstera · jardín tropical','JARDIN',shrub(24,10,'monstera'))
obj('boj_seto','Boj redondeado · sin maceta','JARDIN',shrub(17,7.6,'box'))
obj('boj_diamond','Topiario Diamond · ónix y oro','HOTEL',shrub(28,6.5,'box',(6,10,'black','gold')),base=10)
obj('olivo_travertino','Olivo de recepción · travertino','HOTEL',shrub(33,8,'olive',(6.9,8,'stone','cream')),scale=1.25,base=8)
obj('ficus_lobby','Ficus de vestíbulo · cerámica marfil','HOTEL',shrub(32,8,'ficus',(6,9,'white','gold')),scale=1.25,base=9)
obj('monstera_laton','Monstera salón VIP · latón','HOTEL',shrub(26,8.4,'monstera',(6.25,6.5,'gold','black')),base=6.5)
obj('helecho_terra','Helecho de hotel · terracota','HOTEL',shrub(16,8,'fern',(5.6,5,'terra','pale')),base=5)
obj('bonsai_recepcion','Bonsái de recepción · bandeja grafito','HOTEL',shrub(14,7,'bonsai',(7,2.8,'black','gold')),True,base=2.8)
for key,name,kind,p in [
 ('orquidea_marfil','Orquídeas marfil · cerámica negra','orchid',(5,5,'black','gold')),
 ('orquidea_magenta','Orquídeas magenta · cerámica blanca','lip',(5,5,'white','stone')),
 ('rosa_vino','Rosas carmesí · jardinera de latón','rose',(6,5,'gold','black',4)),
 ('ave_paraiso','Ave del paraíso · maceta terracota','bird',(5.1,6,'terra','pale')),
 ('hortensia','Hortensias rosa antiguo · jardinera','hydra',(6.5,5,'stone','white')),
 ('lirio_blanco','Lirios blancos · sin maceta','lily',None),
 ('lavanda_silvestre','Lavanda · sin maceta','lav',None),
 ('tulipan_coral','Tulipanes coral · sin maceta','tulip',None),
 ('margaritas','Margaritas blancas · sin maceta','daisy',None),
 ('buganvilla','Buganvilla fucsia · sin maceta','boug',None),
 ('graminea','Gramínea de paseo · sin maceta','grass',None),
]:obj(key,name,'FLORES' if kind!='grass' else 'JARDIN',bloom(kind,p),key.startswith('orquidea'),base=p[1] if p else 0)
for k,n,r,h,c,t in [('onix','Macetón ónix · filete dorado',6.5,11,'black','gold'),('marfil','Macetón marfil · travertino',6.5,9,'stone','white'),('terra','Maceta terracota · vivero',5.5,6,'terra','pale'),('laton','Maceta baja · latón satinado',6,5,'gold','black')]:
 obj('maceta_'+k,n,'MACETAS',lambda b,r=r,h=h,c=c,t=t:pot(b,r,h,c,t),h<=6,base=h)
obj('jardinera_hotel','Jardinera baja · nogal y latón','MACETAS',lambda b:pot(b,7.5,5.6,'wood','gold',4.6),base=5.6)
# Original IDs stay intact, including placed entities and all old resource paths.
moved={
 'MACETAS':('jardinera_cactus','jardinera_suculenta','jardinera_arbusto','indoor_maceta_tela','indoor_maceta_cuadrada','jarron_1','jarron_2','jarron_3'),
 'HOTEL':('metro_villa_plant','indoor_verde','indoor_cubo','indoor_bandeja','indoor_joven','indoor_rack_exposicion','indoor_cogollos','indoor_purpura'),
 'FLORES':('ind_royal_azalea','ind_lavanda','ind_tulipanes','ind_orquideas'),
}

assert len({m['id'] for m in items})==len(items)
group_by_id={pid:group for group,v in moved.items() for pid in v}
group_by_id.update({m['id']:m['group'] for m in items})
src=SOURCE.read_text(encoding='utf-8-sig')
def replace(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
codes=',\n'.join('        Map.entry("%s",PlantGroup.%s)'%(k,v) for k,v in group_by_id.items())
scale_cases='\n'.join('            case "%s" -> new PlantSize(%.6ff,%.6ff,%.6ff);'%(m['id'],m['s'],m['w']/16,m['h']/16) for m in items if m['s']>1 or m['w']>16 or m['h']>16)
patch='''
    private enum PlantGroup {
        TODO("Todas",Material.COMPASS), PALMERAS("Palmeras",Material.JUNGLE_SAPLING),
        HOTEL("Hotel y casino",Material.GOLD_INGOT), JARDIN("Jardín sin maceta",Material.FERN),
        FLORES("Flores",Material.PEONY), MACETAS("Macetas y jardineras",Material.FLOWER_POT);
        final String label; final Material icon;
        PlantGroup(String label,Material icon){this.label=label;this.icon=icon;}
    }
    private static final Map<String,PlantGroup> PLANTS=Map.ofEntries(
''' + codes + '''
    );
    private static boolean isPlant(Spec s){return PLANTS.containsKey(s.id());}
    private record PlantSize(float scale,float width,float height){}
    private static PlantSize plantSize(String id){
        return switch(id){
''' + scale_cases + '''
            default -> null;
        };
    }
    private final class PlantMenu implements InventoryHolder {
        final Inventory inv; final int page,pages; final PlantGroup group;
        PlantMenu(PlantGroup group,int wanted){
            this.group=group;
            List<Spec> rows=new ArrayList<>();
            for(Spec s:specs.values()){
                PlantGroup actual=PLANTS.get(s.id());
                if(actual!=null&&(group==PlantGroup.TODO||group==actual))rows.add(s);
            }
            rows.sort(Comparator.comparing((Spec s)->!s.id().startsWith("bot_"))
                .thenComparingInt(s->PLANTS.get(s.id()).ordinal()));
            pages=Math.max(1,(rows.size()+PAGE-1)/PAGE);
            page=Math.max(0,Math.min(wanted,pages-1));
            inv=Bukkit.createInventory(this,54,Component.text("Plantas | "+group.label+" | "+(page+1)+"/"+pages));
            for(PlantGroup choice:PlantGroup.values()){
                ItemStack icon=named(choice.icon,choice.label);
                ItemMeta meta=icon.getItemMeta();
                meta.setEnchantmentGlintOverride(choice==group);icon.setItemMeta(meta);
                inv.setItem(choice.ordinal(),icon);
            }
            for(int i=0;i<PAGE&&page*PAGE+i<rows.size();i++)inv.setItem(9+i,item(rows.get(page*PAGE+i)));
            if(page>0)inv.setItem(45,named(Material.ARROW,"Anterior"));
            inv.setItem(49,named(Material.BARRIER,"Cerrar"));
            if(page+1<pages)inv.setItem(53,named(Material.ARROW,"Siguiente"));
        }
        @Override public Inventory getInventory(){return inv;}
    }
    private void openPlants(Player p,PlantGroup group,int page){
        if(p.hasPermission(PERM))p.openInventory(new PlantMenu(group,page).getInventory());
    }
    private void clickPlants(InventoryClickEvent e,Player p,PlantMenu m){
        int slot=e.getRawSlot();
        if(!p.hasPermission(PERM)){e.setCancelled(true);return;}
        if(slot<0)return;
        if(slot>=54){
            if(e.isShiftClick()||e.getAction()==InventoryAction.COLLECT_TO_CURSOR)e.setCancelled(true);
            return;
        }
        e.setCancelled(true);
        if(slot<PlantGroup.values().length){
            PlantGroup next=PlantGroup.values()[slot];
            getServer().getScheduler().runTask(this,(Runnable)()->openPlants(p,next,0));return;
        }
        if(slot==49){getServer().getScheduler().runTask(this,(Runnable)()->p.closeInventory());return;}
        if(slot==45&&m.page>0||slot==53&&m.page+1<m.pages){
            int next=slot==45?m.page-1:m.page+1;
            getServer().getScheduler().runTask(this,(Runnable)()->openPlants(p,m.group,next));return;
        }
        if(slot<9||slot>=9+PAGE||(!e.isLeftClick()&&!e.isRightClick()))return;
        ItemStack selected=e.getCurrentItem();
        if(selected==null||selected.getType().isAir())return;
        ItemStack copy=selected.clone();
        if(e.isShiftClick()){copy.setAmount(copy.getMaxStackSize());p.getInventory().addItem(copy);return;}
        if(!p.getItemOnCursor().getType().isAir())return;
        copy.setAmount(e.isRightClick()?copy.getMaxStackSize():1);p.setItemOnCursor(copy);
    }
'''
replace('    private enum Tab {',patch+'\n    private enum Tab {')
replace('if(!Collection.COUPE.has(s)&&(tab==Tab.TODO||section(s)==tab))','if(!isPlant(s)&&!Collection.COUPE.has(s)&&(tab==Tab.TODO||section(s)==tab))')
replace('boolean has(Spec spec){return this==COUPE?', 'boolean has(Spec spec){if(isPlant(spec))return false;return this==COUPE?')
replace('        if(cmd.getName().equals("coches"))','        if(cmd.getName().equals("plantas")){\n            PlantGroup group=PlantGroup.TODO;\n            if(args.length>0){try{group=PlantGroup.valueOf(args[0].toUpperCase(Locale.ROOT));}catch(IllegalArgumentException ex){p.sendMessage("Uso: /plantas [palmeras|hotel|jardin|flores|macetas]");return true;}}\n            openPlants(p,group,0);return true;\n        }\n        if(cmd.getName().equals("coches"))')
replace('    @EventHandler public void click(InventoryClickEvent e){','    @EventHandler public void click(InventoryClickEvent e){\n        if(e.getView().getTopInventory().getHolder() instanceof PlantMenu m&&e.getWhoClicked() instanceof Player p){clickPlants(e,p,m);return;}')
assert src.count('getHolder() instanceof Menu')==2
src=src.replace('if(!(e.getView().getTopInventory().getHolder() instanceof Menu))return;', 'if(!(e.getView().getTopInventory().getHolder() instanceof Menu)&&!(e.getView().getTopInventory().getHolder() instanceof PlantMenu))return;')
assert 'instanceof PlantMenu))return' in src
replace('            if(isFaro)display.setRotation(180f,0f);','''            if(isFaro)display.setRotation(180f,0f);
            PlantSize plant=plantSize(s.id());
            if(plant!=null){
                float scale=plant.scale();
                display.setTransformation(new Transformation(new Vector3f(0,(scale-1)*.5f,0),new Quaternionf(),new Vector3f(scale,scale,scale),new Quaternionf()));
                display.setDisplayHeight(plant.height()+1);display.setDisplayWidth(plant.width()+1);
            }''')
(ROOT/'Furniture.java').write_text(src,encoding='utf-8')
classes=ROOT/'classes';classes.mkdir(exist_ok=True)
stub=ROOT/'compile-base.jar'
with zipfile.ZipFile(LIVE) as before, zipfile.ZipFile(stub,'w',zipfile.ZIP_DEFLATED) as out:
 for n in before.namelist():
  if not (n.startswith('nekomc/furniture/Furniture') and n.endswith('.class')):out.writestr(n,before.read(n))
cp=';'.join(str(p).replace('\\','/') for p in [stub,*sorted((SERVER/'libraries').rglob('*.jar'))])
arg=ROOT/'javac.args'
arg.write_text('-proc:none\n-encoding UTF-8\n--release 25\n-classpath "'+cp+'"\n-d classes\nFurniture.java\n',encoding='utf-8')
subprocess.run([str(JDK/'javac.exe'),'@javac.args'],cwd=ROOT,check=True)
add={}
add['assets/nekomc/textures/block/botanica/paleta.png']=texbuf.getvalue()
rows=[];coll=[]
for m in items:
 id,s,h,w=m['id'],m['s'],m['h'],m['w']
 g=m['g']
 elem=[]
 for x,y,z,X,Y,Z,k in g:
  i=K.index(k); ou,ov=i%8*2,i//8*2
  points=[[round(8+x/s,4),round(y/s,4),round(8+z/s,4)],[round(8+X/s,4),round(Y/s,4),round(8+Z/s,4)]]
  assert all(-16<=v<=32 for p in points for v in p)
  elem.append({'from':points[0],'to':points[1],'faces':{f:{'texture':'#p','uv':[ou+.03,ov+.03,ou+1.97,ov+1.97]} for f in ('up','down','east','west','north','south')}})
 gui=min(1.02,13*s/max(h,w))
 model={'ambientocclusion':True,'textures':{'p':'nekomc:block/botanica/paleta','particle':'nekomc:block/botanica/paleta'},
   'elements':elem,'display':{'gui':{'rotation':[16,32,0],'scale':[gui]*3,'translation':[0,round((8-h/(2*s))*gui*.94,2),0]},
   'ground':{'scale':[.33]*3},'firstperson_righthand':{'scale':[.5]*3},'thirdperson_righthand':{'scale':[.39]*3}}}
 add['assets/nekomc/models/block/botanica/'+id+'.json']=js(model)
 add['assets/nekomc/items/furniture/'+id+'.json']=js({'model':{'type':'minecraft:model','model':'nekomc:block/botanica/'+id}})
 rows.append('\t'.join(map(str,[id,m['name'],'Botánica / '+m['group'],'surface' if m['surf'] else 'floor',.1,0,.1,15.9,round(h,3),15.9,0,0])))
 coll.append(id+'\tinteraction\t')

def render():
 W=1540;tileW=220;tileH=206;H=126+math.ceil(len(items)/7)*tileH
 im=Image.new('RGB',(W,H),'#101e1b');d=ImageDraw.Draw(im)
 regular=Path(r'C:\Windows\Fonts\segoeui.ttf')
 bold=Path(r'C:\Windows\Fonts\segoeuib.ttf')
 def font(s,b=False):return ImageFont.truetype(str(bold if b else regular),s)
 d.text((32,17),'NEKOMC    /    BOTÁNICA',fill='#e9cf87',font=font(18,True))
 d.text((32,44),'Vivero Diamond',fill='#f9f2da',font=font(41,True))
 d.text((32,98),'Vista de los modelos voxel · palmeras, plantas de vestíbulo, jardín, flores y maceteros',fill='#acbcac',font=font(17))
 for i,m in enumerate(items):
  x=i%7*tileW;y=126+i//7*tileH;grp=m['group']
  d.rounded_rectangle((x+5,y+4,x+tileW-7,y+tileH-6),radius=10,fill='#192d26',outline='#344f40')
  d.text((x+15,y+12),grp,fill='#d3b878',font=font(12,True))
  # Orthographic model sheet: project original geometry and painter-sort visible faces.
  g=m['g'];ang=.58; tilt=.26
  axes=(math.cos(ang),math.sin(ang))
  mag=min(4.3,112/max(m['h']+.22*m['w'],1),144/max(m['w'],1))
  def view(p):
   X,Y,Z=p
   return X*axes[0]-Z*axes[1],Y-(X*axes[1]+Z*axes[0])*tilt,X*axes[1]+Z*axes[0]+Y*tilt
  faces=[]
  for X,Y,Z,U,V,T,c in g:
   for face,shade in [
    ([(X,V,Z),(U,V,Z),(U,V,T),(X,V,T)],1.16),
    ([(U,Y,Z),(U,V,Z),(U,V,T),(U,Y,T)],.85),
    ([(X,Y,T),(U,Y,T),(U,V,T),(X,V,T)],.98)]:
    v=[view(p) for p in face]
    faces.append((sum(p[2] for p in v)/4,[(x+110+p[0]*mag,y+155-p[1]*mag) for p in v],rgb(c,shade)))
  for _,p,c in sorted(faces,key=lambda v:v[0]):d.polygon(p,fill=c)
  label,*sub=m['name'].split(' · ',1)
  d.text((x+15,y+159),label,fill='#f1eddf',font=font(15,True))
  d.text((x+15,y+181),sub[0] if sub else 'pieza decorativa',fill='#9db9a5',font=font(13))
 im.save(ROOT/'Vista-Vivero-Diamond.png')
render()
with zipfile.ZipFile(BASE) as base, zipfile.ZipFile(ROOT/'pack.zip','w',zipfile.ZIP_DEFLATED) as out:
 assert not (set(base.namelist())&set(add))
 for n in base.namelist():out.writestr(n,base.read(n))
 for n,b in add.items():out.writestr(n,b)
name='NekoMC-Furniture-Plantas-'+sha(ROOT/'pack.zip','sha1')[:12]+'.zip'
pack=ROOT/name
if pack.exists():pack.unlink()
(ROOT/'pack.zip').rename(pack)
jar=ROOT/'NekoMCCatalog.jar'
with zipfile.ZipFile(LIVE) as before, zipfile.ZipFile(jar,'w',zipfile.ZIP_DEFLATED) as out:
 old=before.read('catalog.tsv').decode()
 all_ids={l.split('\t')[0] for l in old.splitlines() if l}
 assert all_ids.isdisjoint([m['id'] for m in items])
 assert set(group_by_id)-{m['id'] for m in items}<=all_ids
 for n in before.namelist():
  if n.startswith('nekomc/furniture/Furniture') and n.endswith('.class'):continue
  b=before.read(n)
  if n=='catalog.tsv':b=b.rstrip(b'\r\n')+b'\n'+u('\n'.join(rows)+'\n')
  if n=='collision.tsv':b=b.rstrip(b'\r\n')+b'\n'+u('\n'.join(coll)+'\n')
  if n=='plugin.yml':
   b=b.replace(b"version: '3.0-beta6'",b"version: '3.0-beta7'")
   b=b.replace(b'commands:\n',b'commands:\n  plantas:\n    description: Vivero y plantas decorativas\n    permission: nekomc.catalog\n')
   assert b'  plantas:' in b
  out.writestr(n,b)
 for p in (classes/'nekomc/furniture').glob('Furniture*.class'):out.write(p,p.relative_to(classes).as_posix())
with zipfile.ZipFile(LIVE) as before, zipfile.ZipFile(jar) as after, zipfile.ZipFile(BASE) as oldpack, zipfile.ZipFile(pack) as newpack:
 assert not after.testzip() and not newpack.testzip()
 assert set(before.namelist())<=set(after.namelist())
 assert all(before.read(n)==after.read(n) for n in before.namelist() if n not in ('catalog.tsv','collision.tsv','plugin.yml') and not re.fullmatch(r'nekomc/furniture/Furniture[^/]*\.class',n))
 assert after.read('catalog.tsv').decode().splitlines()[:len(old.splitlines())]==old.splitlines()
 assert all(oldpack.read(n)==newpack.read(n) for n in oldpack.namelist())
 for m in items:
  it=json.loads(newpack.read('assets/nekomc/items/furniture/'+m['id']+'.json'))
  domain,rel=it['model']['model'].split(':')
  assert 'assets/'+domain+'/models/'+rel+'.json' in add
manifest={'packName':name,'sha1':sha(pack,'sha1'),'pack':sha(pack),'jar':sha(jar),'oldSha1':sha(BASE,'sha1'),'oldJar':oldhash,'publicPath':'plantas/'+name}
(ROOT/'hashes.json').write_bytes(js(manifest))
print('PASS: catalog rows, resources, binary scope. New:',len(items),'moved:',len(group_by_id)-len(items), 'pack:',name)
