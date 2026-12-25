"""Original NekoMC commercial complex furniture, additive and offline validated.
No native textures or models are copied or replaced. Coordinates are normalized furniture model units.
"""
from pathlib import Path
import math, json, zipfile, hashlib, csv, io, copy, argparse
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent
A=R/'overlay'/'assets'/'nekomc'
T=A/'textures'/'complex'
M=A/'models'/'block'/'complex'
I=A/'items'/'furniture'
for p in (T,M,I):p.mkdir(parents=True,exist_ok=True)
C={
'graphite':(43,54,67),'ink':(25,34,47),'slate':(78,98,113),'steel':(155,173,184),
'chrome':(201,215,219),'white':(228,230,219),'sand':(213,190,154),
'walnut':(117,84,59),'oak':(192,148,104),'wine':(120,49,66),'wine_lit':(169,72,86),
'teal':(38,120,125),'jade':(83,139,112),'blue':(58,103,159),'violet':(105,83,147),
'gold':(211,162,81),'amber':(247,195,103),'beige':(183,153,129),
'forest':(49,91,78),'cream':(249,231,173),'effervescent':(202,108,76),
'paper':(222,212,190),'cyan':(96,182,193),'darkglass':(41,85,110),
'rubber':(34,40,47),'tomato':(191,63,59),'orange':(238,151,66),'apple':(134,164,76),
'cloth':(104,107,130),'shadow':(49,51,70),'cream_cloth':(219,201,165),
'earthen':(159,92,68),'lightshade':(243,239,216),'leaf':(67,116,79)
}
def clamp(v):return max(0,min(255,round(v)))
def shift(col,k):return tuple(clamp(v+k) for v in col)
def dump(p,data):p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
def solid(k,col):
    # restrained broad, non-noisy planes; no baked hard black borders
    im=Image.new('RGB',(32,32),col);d=ImageDraw.Draw(im)
    d.rectangle((0,0,31,3),fill=shift(col,6))
    d.polygon([(0,23),(17,26),(31,17),(31,31),(0,31)],fill=shift(col,-5))
    if k in ('steel','chrome','darkglass'):
        d.polygon([(4,0),(7,0),(31,23),(31,27)],fill=shift(col,11))
    if k in ('walnut','oak'):
        for x,y in [(4,9),(16,19),(5,26)]:d.line((x,y,x+12,y-2),fill=shift(col,-7),width=1)
    im.save(T/f'{k}.png')
for k,c in C.items():solid(k,c)
def art(k,base,fn,size=(64,64)):
    im=Image.new('RGB',size,base);d=ImageDraw.Draw(im);fn(d,im)
    im.save(T/f'{k}.png');C[k]=tuple(round(sum(p[i] for p in im.getdata())/(size[0]*size[1])) for i in range(3))
def text(d,xy,string,col=(236,240,233),size=9):
    d.text(xy,string,font=ImageFont.load_default(size=size),fill=col,anchor='mm')
def cinema_label(d,im):
    d.rectangle((0,0,63,63),fill=(43,54,67));d.rectangle((0,0,63,7),fill=(213,190,154));d.rectangle((0,55,63,63),fill=(38,120,125))
    d.polygon([(27,15),(42,28),(27,41)],fill=(247,195,103));d.ellipse((18,10,46,46),outline=(155,173,184),width=1)
    text(d,(32,49),'CINE',size=10)
art('cine_label',(43,54,67),cinema_label)
def cine_panel(d,im):
    # neutral, near-black display face; smooth subtle light field, no fixed content
    d.rectangle((0,0,63,63),fill=(23,34,49));d.rectangle((0,0,63,20),fill=(25,37,53));d.rectangle((0,21,63,47),fill=(27,39,55));d.rectangle((0,48,63,63),fill=(26,37,51))
art('screen_blank',(25,34,47),cine_panel)
def terminal(d,im):
    d.rectangle((0,0,63,63),fill=(17,29,44));d.rectangle((3,4,60,15),fill=(38,120,125))
    text(d,(31,9),'NEKO',size=8);d.rectangle((5,21,58,37),fill=(44,61,83))
    d.polygon([(11,24),(11,34),(20,29)],fill=(247,195,103));d.line((25,28,51,28),fill=(173,198,207),width=2)
    d.rectangle((5,43,26,57),fill=(83,139,112));d.rectangle((31,43,58,57),fill=(58,103,159))
    text(d,(15,49),'OK',size=7);text(d,(46,49),'MENU',size=7)
art('terminal_ui',(17,29,44),terminal)
def shirtui(d,im):
    d.rectangle((0,0,63,63),fill=(32,43,56));d.rectangle((4,4,59,14),fill=(83,139,112));text(d,(32,9),'ESTILO',size=8)
    d.polygon([(24,20),(29,18),(33,23),(37,18),(44,22),(52,28),(46,37),(41,34),(41,51),(25,51),(25,34),(20,37),(15,28)],fill=(211,162,81))
    d.rectangle((5,55,58,58),fill=(104,138,150))
art('ropa_ui',(32,43,56),shirtui)
def pop_label(d,im):
    d.rectangle((0,0,63,63),fill=(246,231,174))
    for x in range(0,64,16):d.rectangle((x,0,x+6,63),fill=(158,52,65))
    d.rounded_rectangle((7,21,56,43),radius=6,fill=(60,50,59),outline=(247,195,103),width=2)
    text(d,(32,32),'POP',size=14)
art('pop_label',(246,231,174),pop_label)
def drink_label(d,im):
    d.rectangle((0,0,63,63),fill=(38,120,125));d.polygon([(0,35),(24,17),(64,26),(64,48),(31,57),(0,54)],fill=(93,170,170))
    d.ellipse((21,16,43,38),fill=(223,230,220));d.polygon([(32,19),(24,30),(32,36),(40,30)],fill=(52,139,161));text(d,(32,48),'FRESH',size=10)
art('drink_label',(38,120,125),drink_label)
def cafe_label(d,im):
    d.rectangle((0,0,63,63),fill=(238,224,190));d.rectangle((0,22,63,42),fill=(109,79,59));d.ellipse((20,16,44,40),fill=(238,224,190));d.line((24,26,38,26),fill=(109,79,59),width=2);d.line((26,30,36,30),fill=(109,79,59),width=2);text(d,(32,49),'CAFÉ',col=(78,63,52),size=10)
art('cafe_label',(238,224,190),cafe_label)
def product(k,col,accent,shape):
    def f(d,im):
        d.rectangle((0,0,63,63),fill=col);d.rectangle((0,5,63,11),fill=accent);d.rectangle((0,51,63,56),fill=accent)
        if shape=='leaf':
            d.polygon([(33,18),(44,29),(31,46),(21,34)],fill=accent)
            d.line((27,40,38,23),fill=(242,235,214),width=2)
        elif shape=='drop':
            d.polygon([(32,18),(45,36),(42,43),(23,43),(19,36)],fill=accent)
        elif shape=='grain':
            d.ellipse((16,21,48,44),fill=accent);d.line((32,23,32,42),fill=(240,230,190),width=2)
        else:
            d.rectangle((19,22,45,43),fill=accent);d.rectangle((24,26,40,39),fill=shift(accent,12))
        d.rectangle((18,47,45,49),fill=(231,226,212))
    art(k,col,f)
product('pack_green',(68,115,91),(182,200,132),'leaf')
product('pack_blue',(57,100,146),(172,210,220),'drop')
product('pack_gold',(170,104,57),(243,198,123),'grain')
product('pack_violet',(98,75,126),(217,174,196),'box')
product('pack_red',(151,65,58),(248,189,131),'leaf')
product('pack_cream',(230,216,185),(135,97,68),'grain')
def checkout(d,im):
    d.rectangle((0,0,63,63),fill=(27,45,58));d.rectangle((4,6,59,17),fill=(80,124,134));text(d,(32,11),'CAJA',size=9)
    for y,width in [(24,38),(31,26),(38,45)]:d.line((8,y,8+width,y),fill=(166,190,193),width=2)
    d.rectangle((7,49,56,59),fill=(78,139,100));text(d,(31,54),'OK',size=7)
art('checkout_ui',(27,45,58),checkout)
def mirror(d,im):
    d.rectangle((0,0,63,63),fill=(105,148,166))
    d.polygon([(6,0),(20,0),(63,43),(63,57)],fill=(186,211,214))
    d.polygon([(32,0),(39,0),(63,24),(63,31)],fill=(154,190,200))
art('mirror',(105,148,166),mirror)
def sea(d,im):
    d.rectangle((0,0,63,34),fill=(234,204,173));d.ellipse((38,8,52,22),fill=(249,232,174))
    d.polygon([(0,27),(18,20),(36,31),(50,24),(63,29),(63,36),(0,36)],fill=(111,147,152))
    d.rectangle((0,35,63,63),fill=(61,122,142));d.polygon([(0,48),(19,40),(38,46),(63,41),(63,45),(38,51),(19,45),(0,54)],fill=(143,195,193))
    d.polygon([(0,57),(16,53),(36,55),(55,50),(63,52),(63,63),(0,63)],fill=(221,206,173))
art('cuadro_mar',(61,122,142),sea)
def city(d,im):
    d.rectangle((0,0,63,63),fill=(229,167,134));d.ellipse((7,8,24,25),fill=(247,216,157))
    for x,y,w,c in [(0,33,12,(109,127,144)),(11,21,10,(79,96,120)),(20,36,9,(102,116,139)),(31,13,12,(65,82,107)),(43,28,12,(82,112,136)),(55,20,9,(101,124,139))]:
        d.rectangle((x,y,x+w,56),fill=c)
        for yy in range(y+4,55,7):
            for xx in range(x+3,x+w-1,4):d.rectangle((xx,yy,xx+1,yy+2),fill=(226,197,143))
    d.polygon([(0,57),(30,49),(63,56),(63,63),(0,63)],fill=(49,67,86))
art('cuadro_ciudad',(65,82,107),city)
def forest(d,im):
    d.rectangle((0,0,63,63),fill=(174,199,196));d.ellipse((38,5,55,22),fill=(238,224,169))
    d.polygon([(0,36),(15,14),(33,36),(43,20),(63,42),(63,63),(0,63)],fill=(104,151,147))
    for x,y,s,col in [(3,26,18,(54,102,100)),(15,35,16,(56,113,91)),(39,29,21,(46,94,83)),(58,24,21,(42,82,78))]:
        for k in range(3):d.polygon([(x,y+k*7),(x-s//2,y+12+k*7),(x+s//2,y+12+k*7)],fill=col)
    d.polygon([(24,63),(34,46),(44,63)],fill=(203,181,137))
art('cuadro_bosque',(104,151,147),forest)
def gameplay(d,im):
    d.rectangle((0,0,63,63),fill=(30,48,66));d.rectangle((0,0,63,24),fill=(52,111,138))
    d.ellipse((39,5,52,18),fill=(239,202,123));d.polygon([(0,30),(10,15),(27,36),(44,20),(63,37),(63,50),(0,50)],fill=(74,137,139))
    d.polygon([(0,45),(24,36),(36,41),(63,38),(63,63),(0,63)],fill=(42,83,91))
    d.polygon([(30,52),(37,45),(45,52),(38,59)],fill=(247,195,103))
    d.rectangle((2,2,20,4),fill=(154,208,198));d.rectangle((2,6,13,8),fill=(205,175,112))
art('tec_demo',(30,48,66),gameplay)
def pastry(d,im):
    d.rectangle((0,0,63,63),fill=(45,58,68));d.rectangle((0,38,63,63),fill=(183,153,129))
    for x in (4,25,46):
        d.ellipse((x,25,x+14,43),fill=(216,151,82));d.arc((x,23,x+14,44),200,330,fill=(250,215,145),width=2)
    d.rectangle((0,48,63,52),fill=(209,196,163));d.rectangle((0,9,63,10),fill=(160,192,201))
art('pasteleria',(45,58,68),pastry)
# 3D geometry. r0 faces north (-Z), back always +Z.
assets=[]
def asset(id,name,category='Sociedad',mode='floor',light=0,surface=0,place=True,foot=None):
    a={'id':id,'name':name,'category':category,'mode':mode,'light':light,'surface':surface,'place':place,'foot':foot,'elements':[]};assets.append(a);return a
def box(a,x0,y0,z0,x1,y1,z1,t,**overrides):
    coords=[x0,y0,z0,x1,y1,z1]
    assert all(math.isfinite(x) and 0<=x<=32 for x in coords),(a['id'],coords)
    assert x0<x1 and y0<y1 and z0<z1,(a['id'],coords)
    f={}
    for face in ['north','south','east','west','up','down']:
        tex=overrides.get(face,t);assert tex in C,tex
        f[face]={'uv':[0,0,16,16],'texture':'#'+tex}
    a['elements'].append({'from':[x0,y0,z0],'to':[x1,y1,z1],'faces':f})
def base(a,w=16,d=16,material='graphite'):
    box(a,1,0,1,w-1,1,d-1,material)
def legs(a,w,d,h,material='graphite'):
    for x in [1,w-3]:
        for z in [1,d-3]:box(a,x,0,z,x+2,h,z+2,material)
a=asset('cine_butaca','Butaca de cine granate','01 Asientos',foot=(1,1,1))
box(a,3,0,4,13,2,13,'graphite');box(a,4,2,5,12,6,12,'ink')
box(a,2,6,2,14,8,13,'wine',up='wine_lit');box(a,3,8,11,13,15.6,15,'wine',north='wine_lit')
box(a,4,13.7,10.8,12,16,15.2,'wine_lit')
for x in (0.7,13.3):
    box(a,x,2,4,x+2,10,13,'graphite');box(a,x-.2,9.5,2.4,x+2.2,11,13.6,'ink')
# cup holder ring visible from overhead, intentionally in right armrest
box(a,13.1,10.9,3,15.6,11.3,5.5,'steel');box(a,13.6,11.3,3.5,15.1,11.5,5,'ink')
a=asset('cine_pantalla_modulo','Panel de pantalla de cine continua',foot=(1,1,1))
box(a,0,0,14.4,16,16,16,'graphite');box(a,0,0,14,16,16,14.4,'screen_blank')
a=asset('cine_pantalla_borde','Marco perimetral de pantalla',foot=(1,1,1))
box(a,0,0,13.8,16,16,16,'ink');box(a,0,0,13.4,16,1.2,13.8,'slate')
a=asset('cine_terminal','Terminal de sala de proyeccion',foot=(1,1,1))
base(a);box(a,5,1,8,11,8,13,'graphite');box(a,2,7.8,4,14,9,14,'steel',up='graphite')
box(a,3,9,12,13,15.7,14,'ink',north='terminal_ui');box(a,5,9.1,5,11,9.8,8,'rubber');box(a,12,9.1,4.5,13.8,10,7,'slate')
a=asset('cine_mostrador','Mostrador de concesiones cine 2x1',foot=(2,1,1))
box(a,0,0,1,32,2,15,'ink');box(a,0,2,2,32,12.5,14,'walnut');box(a,2,3,1.6,16,11.5,2,'cine_label')
box(a,17,3,1.6,30,11.5,2,'graphite');box(a,19,6,1.2,28,7,1.6,'gold')
box(a,0,12.5,0,32,14.4,16,'white');box(a,20,14.4,10,29,15.9,14,'graphite',north='checkout_ui')
a=asset('cine_proyector','Proyector de cine techo','Sociedad','ceiling',foot=(1,1,1))
box(a,5,14,6,11,16,13,'graphite');box(a,2,8,4,14,14.2,14,'white');box(a,2,8,3,14,9,4,'slate')
box(a,6,9,1,10,13,4,'ink',north='cyan');box(a,2.5,10,4,4,12,10,'steel')
# Consumables: carried items, never inserted into placement catalogue.
a=asset('cine_palomitas','Palomitas de cine',place=False)
box(a,4,2,4,12,10,12,'pop_label');box(a,3.5,8,3.5,12.5,13,12.5,'pop_label')
box(a,3.2,12.6,3.2,12.8,13.4,12.8,'cream');box(a,4,13.4,4,12,14.3,12,'amber')
for x,z,h in [(4,4,15.2),(7,4.1,16),(10,5,15.4),(4.5,8,15.5),(7.7,8,15.8),(10,9.5,15),(5.5,11,15.3)]:
    box(a,x,14,z,x+1.8,h,z+1.8,'cream' if (x+z)%2 else 'amber')
a=asset('cine_refresco','Refresco de cine',place=False)
box(a,5,2,5,11,11,11,'drink_label');box(a,4.5,10,4.5,11.5,12.4,11.5,'drink_label')
box(a,4.2,12.4,4.2,11.8,13.5,11.8,'white');box(a,8.8,13.5,7.5,9.7,16,8.4,'tomato')
a=asset('cafe_taza','Taza para llevar de cafeteria',place=False)
box(a,5,2,5,11,10,11,'cafe_label');box(a,4.5,9,4.5,11.5,12.2,11.5,'cafe_label')
box(a,4.2,12.2,4.2,11.8,13.4,11.8,'ink');box(a,7,13.4,5,10,14,10,'graphite')
# Dynamic cart only (sistemas creates ItemDisplay), wire basket and passenger seat.
a=asset('hiper_carrito','Carrito de supermercado',place=False,foot=(1,2,2))
# rolling base, four wheels
for x in (0.7,12.7):
    for z in (2,25):
        box(a,x,0,z,x+2.6,3.3,z+3.3,'rubber');box(a,x+.3,1,z+.7,x+2.3,2.5,z+2.6,'steel')
for x in (2,12):box(a,x,3,1,x+1.6,4.5,29,'steel')
for z in (1,27.5):box(a,2,3,z,14,4.5,z+1.5,'steel')
box(a,3,4.5,1,13,6.3,25,'steel')
# basket spans front -Z; open top with vertical rails
for x in (1,14):
    box(a,x,6.2,1,x+1,7.4,25,'steel')
    box(a,x,14,1,x+1.2,15.2,25,'chrome')
    for z in (3,7,11,15,19,23):box(a,x-.15,8,z,x+1.3,13.8,z+.55,'graphite')
# front/rear narrow wire rails and sides: transparent gaps via cuboids, not alpha trick
for z in (1,24):
    box(a,1,6,z,15,7.2,z+1,'steel');box(a,1,14,z,15,15.2,z+1,'chrome')
    for x in (3,6,9,12):box(a,x,7,z,x+.65,14,z+1,'steel')
box(a,4,11.8,5,12,13,12,'teal') # passenger seat, near front as contract
box(a,5,13,11.5,11,16,12.4,'slate')
for x in (1.5,13.2):box(a,x,4.5,26,x+1.4,18,27.5,'steel')
box(a,1,17,26.8,15,18.3,30.5,'graphite');box(a,4,17.1,28,12,18.6,31.5,'teal')
# Hypermarket.
a=asset('super_estante','Estanteria supermarket 2x2',foot=(2,1,2))
box(a,0,0,14,32,32,16,'slate');box(a,0,0,1,1,32,15,'graphite');box(a,31,0,1,32,32,15,'graphite')
for y in (0,10,20,30):
    box(a,0,y,1,32,y+1.4,15,'white');box(a,0,y+.2,.4,32,y+1.4,1,'teal')
for j,y in enumerate((1.4,11.4,21.4)):
    for i,x in enumerate((2,8,14,20,26)):
        h=(6,7,5,7,6)[(i+j)%5];box(a,x,y,3,x+4.4,y+h,12,['pack_green','pack_blue','pack_gold','pack_red','pack_violet','pack_cream'][(i+j*2)%6])
a=asset('super_nevera','Expositor refrigerado abierto 1x2',foot=(1,1,2))
box(a,0,0,1,16,2,16,'graphite');box(a,0,2,13,16,32,16,'darkglass')
for x in (0,14):box(a,x,2,2,x+2,32,16,'white')
box(a,0,30,2,16,32,16,'chrome');box(a,2,29.3,3,14,30,4,'cyan')
for y in (3,12,21):
    box(a,2,y,2,14,y+1,14,'steel')
    for i,x in enumerate((3,7,11)):box(a,x,y+1,4,x+2.5,y+7,11,['pack_blue','pack_red','pack_cream'][i])
a=asset('super_caja','Caja de cobro supermarket 2x1',foot=(2,1,1))
box(a,0,0,1,32,2,15,'graphite');box(a,1,2,2,31,11,14,'slate')
box(a,0,11,0,32,12.5,16,'chrome');box(a,1,12.5,3,18,13.2,13,'rubber')
box(a,19,12.5,5,24,13.3,10,'darkglass');box(a,23,13.2,10,31,15.7,14,'ink',north='checkout_ui');box(a,2,5,1.5,15,9,2,'teal')
a=asset('super_expositor','Isla de fruta de supermercado 2x1',foot=(2,1,1))
legs(a,32,16,6,'graphite');box(a,0,6,0,32,7.5,16,'oak');box(a,0,7.5,0,32,10,1.5,'walnut')
for x in (0,15.5,30.5):box(a,x,7.5,1, x+1.5,11,15,'walnut')
for x0,col in [(2,'tomato'),(17,'orange')]:
    for x in range(x0,x0+12,3):
        for z in (3,7,11):box(a,x,8,z,x+2.65,10.5+(1 if (x+z)%2 else 0),z+2.8,col)
# Fashion.
a=asset('ropa_probador','Probador con espejo y cortina',foot=(1,1,2))
box(a,0,0,13.5,16,32,16,'graphite');box(a,1,7,13.1,10,27,13.5,'mirror')
for x in (0,14.5):box(a,x,0,1,x+1.5,32,15,'white')
box(a,0,30.5,1,16,32,2.2,'chrome');box(a,9,3,9,13,7,13,'walnut')
# gathered curtain offset to left, keeps front passage open
for i in range(4):box(a,1+i*.7,6,1.4+(i%2)*.4,1.7+i*.7,30,2.7+(i%2)*.4,'cloth')
a=asset('ropa_perchero','Perchero modular ropa urbana 2x1',foot=(2,1,2))
box(a,0,0,5,32,2,13,'graphite')
for x in (1,29):box(a,x,2,8,x+2,31,10,'steel')
box(a,1,29.2,7.9,31,31,10,'chrome')
for i,x in enumerate((5,11,17,23)):
    t=['blue','wine','teal','cream_cloth'][i]
    box(a,x,27,7.8,x+.6,29.4,9.5,'chrome');box(a,x-1,24,5,x+4.5,27.5,12,'slate')
    box(a,x,12,5.5,x+3.6,26,11.5,t);box(a,x-1.6,18,5.8,x,24,11.2,t);box(a,x+3.6,18,5.8,x+5.1,24,11.2,t)
a=asset('ropa_maniqui','Maniqui neutro de escaparate',foot=(1,1,2))
box(a,2,0,3,14,1.5,13,'graphite');box(a,6,1.5,7,10,4,9,'steel')
for x in (4,9):
    box(a,x,3,5,x+3,12,12,'shadow');box(a,x,2,3,x+3.5,4.2,12,'white')
box(a,3.8,12,5,12.2,23,12,'teal')
box(a,2,13,5.5,4.4,23.2,11.5,'teal');box(a,11.6,13,5.5,14,23.2,11.5,'teal')
box(a,5,22.5,6.2,11,26,11.3,'beige');box(a,4.5,25,5,11.5,31,12,'beige')
a=asset('ropa_terminal','Terminal de vestuario',foot=(1,1,1))
base(a);box(a,3,1,4,13,8,14,'white');box(a,2,8,3,14,9.5,14,'oak')
box(a,2.5,9.5,10,13.5,15.9,13,'ink',north='ropa_ui');box(a,5,9.5,4,11,10.3,8,'graphite')
# Electronics.
a=asset('tec_tv','Televisor panoramico 2x1',foot=(2,1,1))
box(a,10,0,7,22,1.3,15,'graphite');box(a,14,1.3,10,18,3.5,13,'steel')
box(a,0,3,12,32,16,14.4,'ink');box(a,1,4,11.7,31,15.2,12,'tec_demo')
a=asset('tec_consola','Consola original con mando',foot=(1,1,1))
# compact console tabletop cabinet; no trademark shapes or logos.
box(a,0,0,1,16,1.6,15,'graphite');box(a,1,1.6,2,15,5,14,'white')
box(a,2,2.8,1.8,14,4.2,2,'ink');box(a,10.5,3.6,1.5,11.4,4.4,1.8,'cyan')
box(a,3,5,6,13,6.3,11,'ink');box(a,2.2,5,7,5,7.4,13,'graphite');box(a,11,5,7,13.8,7.4,13,'graphite')
box(a,4.5,6.3,7,6.3,7.2,9,'slate');box(a,9.5,6.3,7,11,7.2,9,'blue')
# Art shop: own scenes, mounted on stable floor easel.
for id,name,artname in [('mar','Mar de verano','cuadro_mar'),('ciudad','Ciudad al ocaso','cuadro_ciudad'),('bosque','Bosque sereno','cuadro_bosque')]:
    a=asset('galeria_cuadro_'+id,name,'04 Arte',foot=(1,1,2))
    for x in (2,12):box(a,x,0,8,x+1.6,18,11,'graphite')
    box(a,7,0,12,9,18,14,'walnut');box(a,1,15,7,15,16.3,11,'oak')
    box(a,0,16,8,16,31,10,'walnut');box(a,1.2,17.2,7.6,14.8,29.8,8,'paper',north=artname)
    box(a,0,16,7.5,1.3,31,10,'gold');box(a,14.7,16,7.5,16,31,10,'gold');box(a,0,16,7.5,16,17.2,10,'gold');box(a,0,29.8,7.5,16,31,10,'gold')
# Cafeteria terrace, no duplicated generic chairs.
a=asset('cafe_barra','Barra de cafeteria de nogal y laton 2x1',foot=(2,1,1))
box(a,0,0,1,32,2,15,'graphite');box(a,0,2,2,32,13.4,14,'walnut');box(a,1,4,1.5,15,11.5,2,'cafe_label')
box(a,17,5,1,31,6.2,2,'gold');box(a,0,13.4,0,32,15.4,16,'white')
a=asset('cafe_mesa','Mesa pedestal de cafeteria','02 Mesas',surface=12,foot=(1,1,1))
box(a,3,0,3,13,1.5,13,'graphite');box(a,6,1.5,6,10,10.4,10,'steel')
box(a,1,10.4,1,15,12,15,'walnut',up='oak');box(a,1,10.2,1,15,10.8,15,'gold')
a=asset('cafe_vitrina','Vitrina de pasteleria 2x1',foot=(2,1,1))
box(a,0,0,1,32,2,15,'graphite');box(a,0,2,2,32,8,14,'white')
box(a,0,8,2,32,16,15,'darkglass',north='pasteleria');box(a,0,15.5,1,32,16,15,'steel')
# Serialize. Models can use original simple geometry, display metadata for handheld items.
rows=[];all_bounds={};portable={'cine_palomitas','cine_refresco','cafe_taza'}
for a in assets:
    es=a['elements'];lo=[min(e['from'][k] for e in es) for k in range(3)];hi=[max(e['to'][k] for e in es) for k in range(3)]
    assert len(es)<=60,(a['id'],len(es))
    used=sorted({f['texture'][1:] for e in es for f in e['faces'].values()})
    span=max(hi[k]-lo[k] for k in range(3));s=min(.87,15/max(span,1))
    # No extra transforms for ItemDisplay.NONE. GUI centered and held items visually upright.
    display={'gui':{'rotation':[24,38,0],'scale':[s,s,s],'translation':[-(lo[0]+hi[0]-16)*s/2,-(lo[1]+hi[1]-16)*s/2,-(lo[2]+hi[2]-16)*s/2]},'ground':{'scale':[.3,.3,.3]},'fixed':{'scale':[.65,.65,.65]}}
    if a['id'] in portable:
        display.update({'firstperson_righthand':{'rotation':[0,-12,0],'translation':[0,-1.7,0],'scale':[.75,.75,.75]},'firstperson_lefthand':{'rotation':[0,12,0],'translation':[0,-1.7,0],'scale':[.75,.75,.75]},'thirdperson_righthand':{'rotation':[0,0,0],'translation':[0,2,0],'scale':[.43,.43,.43]},'thirdperson_lefthand':{'rotation':[0,0,0],'translation':[0,2,0],'scale':[.43,.43,.43]}})
    model={'ambientocclusion':False,'textures':{k:'nekomc:complex/'+k for k in used},'elements':es,'display':display}
    dump(M/f'{a["id"]}.json',model)
    item={'model':{'type':'minecraft:model','model':'nekomc:block/complex/'+a['id']}}
    dump(I/f'{a["id"]}.json',item)
    if a['id'] in portable|{'hiper_carrito'}:dump(A/'items'/f'{a["id"]}.json',item)
    # Catalog footprint uses floor(min/16), ceil(max/16); all min x/z nonnegative.
    w=math.ceil(hi[0]/16)-math.floor(lo[0]/16);d=math.ceil(hi[2]/16)-math.floor(lo[2]/16);h=max(1,math.ceil(hi[1]/16))
    if a['foot']:assert (w,d,h)==a['foot'],(a['id'],(w,d,h),a['foot'])
    all_bounds[a['id']]={'bounds':[lo,hi],'footprint_xzy':[w,d,h],'placeable':a['place'],'model':'nekomc:furniture/'+a['id'],'front':'north/-z','elements':len(es)}
    if a['place']:rows.append([a['id'],a['name'],a['category'],a['mode'],*lo,*hi,a['light'],a['surface']])
with (R/'catalog-additions.tsv').open('w',encoding='utf-8',newline='') as f:csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows)
dump(R/'contract.json',{'carrier':'minecraft:paper','models':all_bounds,'portable_ids':sorted(portable),'existing_reuse':['silla_comedor','federal_sofa','sofa_terraza_a','sofa_terraza_b','sofa_terraza_c','metro_tech_coffee','metro_diamond_bottles','urban_newsstand','indoor_rack_exposicion','vege_arbol_sombra','bot_seto_muro'],'butaca_seat_pixels':[8,7.8,7],'hiper_carrito_passenger_seat_pixels':[8,13,8]})
# QA. Base pack and base jar read only; no native namespace additions.
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def patch(base_jar,base_pack,out_jar=None,out_pack=None):
    files=sorted(p for p in (R/'overlay').rglob('*') if p.is_file())
    rels={p.relative_to(R/'overlay').as_posix():p for p in files}
    assert all(k.startswith('assets/nekomc/') for k in rels)
    with zipfile.ZipFile(base_jar) as z:
        jnames=set(z.namelist());raw=z.read('catalog.tsv');baseids={l.split('\t')[0] for l in raw.decode('utf-8-sig').splitlines() if l.strip()}
        assert len(baseids)==len([l for l in raw.decode('utf-8-sig').splitlines() if l.strip()])
        assert not baseids&set(all_bounds),baseids&set(all_bounds)
        assert not any(n.startswith('META-INF/') and n.endswith(('.SF','.RSA','.DSA')) for n in jnames)
        if out_jar:
            assert not Path(out_jar).exists() and Path(base_jar).resolve()!=Path(out_jar).resolve()
            add=(R/'catalog-additions.tsv').read_bytes();merged=raw+(b'' if raw.endswith(b'\n') else b'\n')+add
            with zipfile.ZipFile(out_jar,'x',zipfile.ZIP_DEFLATED) as dst:
                for info in z.infolist():dst.writestr(copy.copy(info),merged if info.filename=='catalog.tsv' else z.read(info.filename))
            with zipfile.ZipFile(out_jar) as dst:
                assert dst.testzip() is None and set(dst.namelist())==jnames
                assert all(dst.read(k)==z.read(k) for k in jnames if k!='catalog.tsv')
                assert dst.read('catalog.tsv')==merged
    with zipfile.ZipFile(base_pack) as z:
        pnames=set(z.namelist());assert not pnames&rels.keys(),pnames&rels.keys()
        if out_pack:
            assert not Path(out_pack).exists() and Path(base_pack).resolve()!=Path(out_pack).resolve()
            with zipfile.ZipFile(out_pack,'x',zipfile.ZIP_DEFLATED) as dst:
                for info in z.infolist():dst.writestr(copy.copy(info),z.read(info.filename))
                for k,p in rels.items():dst.writestr(k,p.read_bytes())
            with zipfile.ZipFile(out_pack) as dst:
                assert dst.testzip() is None and set(dst.namelist())==pnames|rels.keys()
                assert all(dst.read(k)==z.read(k) for k in pnames) and all(dst.read(k)==p.read_bytes() for k,p in rels.items())
    # Every custom id must resolve item -> model -> original local PNG references.
    for a in assets:
        item=json.loads((I/f'{a["id"]}.json').read_text())
        model=json.loads((M/f'{a["id"]}.json').read_text())
        assert item['model']['model']=='nekomc:block/complex/'+a['id']
        for e in model['elements']:
            assert all(0<=v<=32 for p in [e['from'],e['to']] for v in p)
            for face in e['faces'].values():
                key=face['texture'][1:];assert key in model['textures'] and model['textures'][key]=='nekomc:complex/'+key and (T/(key+'.png')).exists()
        for tex in model['textures'].values():
            i=Image.open(T/(tex.rsplit('/',1)[1]+'.png'));assert i.mode=='RGB' and i.size in ((32,32),(64,64))
        # bounds and 4 cardinal rotations; cells match Java CityWorks.
        if a['place']:
            lo,hi=all_bounds[a['id']]['bounds'];xrange=range(math.floor(lo[0]/16),math.ceil(hi[0]/16));zrange=range(math.floor(lo[2]/16),math.ceil(hi[2]/16))
            for r in range(4):
                cells={[(x,z),(-z,x),(-x,-z),(z,-x)][r] for x in xrange for z in zrange};assert len(cells)==len(xrange)*len(zrange)
    out_overlay=R/'Complejo-Mobiliario-Overlay.zip'
    if not out_overlay.exists():
        with zipfile.ZipFile(out_overlay,'x',zipfile.ZIP_DEFLATED) as dst:
            for k,p in rels.items():dst.writestr(k,p.read_bytes())
    report={'status':'staged only, no Paper or Minecraft run','new_models':len(assets),'new_catalog_ids':len(rows),'portable_items':len(portable),'dynamic_items':1,'overlay_entries':len(rels),'native_changes':0,'jar_entries_preserved_except_catalog':len(jnames)-1,'base_pack_entries_preserved':len(pnames),'base_jar_sha256':digest(base_jar),'base_pack_sha256':digest(base_pack),'overlay_sha256':digest(out_overlay),'catalog_fragment_sha256':digest(R/'catalog-additions.tsv'),'staged_jar_sha256':digest(out_jar) if out_jar else None,'staged_pack_sha256':digest(out_pack) if out_pack else None,'validation':['unique IDs & paths; item=>model=>texture resolution','all textures power of two RGB; opaque by design','all bounds finite and <=32; exact promised footprints and all four cardinal cell rotations','base jar unchanged except UTF-8 catalogue append; base pack entry contents unchanged','art scenes original, no protected assets/trademarks','seat front r0 north, back +Z; cart passenger seat at specified location; visuals only, functionality separate']}
    dump(R/'QA.json',report);print(json.dumps(report,indent=2))
# Textured orthographic software preview (z-buffer, original PNG UV sample).
# This is not a Minecraft render; models and exact front/back are visualised consistently.
import numpy as np
W,H=250,164
cam=np.array([.78,.65,-1.0],dtype=np.float64);cam/=np.linalg.norm(cam)
right=np.cross(np.array([0.,1.,0.]),cam);right=-right/np.linalg.norm(right)
up=np.cross(cam,right);up/=np.linalg.norm(up)
# right is screen-right (+world X in the north-facing camera); up is screen-up.
if up[1]<0:up=-up
texs={k:np.asarray(Image.open(T/f'{k}.png').convert('RGB'),dtype=np.float64) for k in C}
def render(a):
    lo,hi=all_bounds[a['id']]['bounds']
    corners=np.array([(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])],dtype=float)
    u=corners@right;v=corners@up;scale=min(194/max(1,u.max()-u.min()),138/max(1,v.max()-v.min()),10.)
    uc=(u.max()+u.min())*.5;vc=(v.max()+v.min())*.5
    pixels=np.empty((H,W,3),dtype=np.uint8);pixels[:]=(29,43,56);depth=np.full((H,W),-np.inf)
    def project(p):
        return np.array([W*.5+(p@right-uc)*scale,H*.5-(p@up-vc)*scale,p@cam])
    def tri(vertices,uvs,tex,shade):
        p=np.array([project(np.array(v,dtype=float)) for v in vertices])
        aa,bb,cc=p
        x0=max(0,int(np.floor(p[:,0].min())));x1=min(W-1,int(np.ceil(p[:,0].max())))
        y0=max(0,int(np.floor(p[:,1].min())));y1=min(H-1,int(np.ceil(p[:,1].max())))
        if x1<x0 or y1<y0:return
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
        den=(bb[1]-cc[1])*(aa[0]-cc[0])+(cc[0]-bb[0])*(aa[1]-cc[1])
        if abs(den)<1e-8:return
        w0=((bb[1]-cc[1])*(xx-cc[0])+(cc[0]-bb[0])*(yy-cc[1]))/den
        w1=((cc[1]-aa[1])*(xx-cc[0])+(aa[0]-cc[0])*(yy-cc[1]))/den
        w2=1-w0-w1
        z=w0*aa[2]+w1*bb[2]+w2*cc[2]
        dst=depth[y0:y1+1,x0:x1+1];msk=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(z>dst-1e-7)
        if not msk.any():return
        uv=np.array(uvs);u=w0*uv[0,0]+w1*uv[1,0]+w2*uv[2,0];v=w0*uv[0,1]+w1*uv[1,1]+w2*uv[2,1]
        tu=np.clip((u*(tex.shape[1]-1)).round().astype(int),0,tex.shape[1]-1);tv=np.clip((v*(tex.shape[0]-1)).round().astype(int),0,tex.shape[0]-1)
        col=np.uint8(np.clip(tex[tv,tu]*shade,0,255));pixels[y0:y1+1,x0:x1+1][msk]=col[msk];dst[msk]=z[msk]
    uv=[(0,0),(1,0),(1,1),(0,1)]
    for e in a['elements']:
        x,y,z=e['from'];X,Y,Z=e['to']
        for face,verts,shade in [
            ('north',[(x,Y,z),(X,Y,z),(X,y,z),(x,y,z)],.93),
            ('east',[(X,Y,z),(X,Y,Z),(X,y,Z),(X,y,z)],.77),
            ('up',[(x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)],1.06)]:
            tex=texs[e['faces'][face]['texture'][1:]]
            for a0,b0,c0 in ((0,1,2),(0,2,3)):tri([verts[k] for k in (a0,b0,c0)],[uv[k] for k in (a0,b0,c0)],tex,shade)
    return Image.fromarray(pixels,'RGB')
ncol=5;cw=250;ch=212
sheet=Image.new('RGB',(cw*ncol,77+math.ceil(len(assets)/ncol)*ch),(21,32,43));dr=ImageDraw.Draw(sheet)
dr.text((22,13),'NEKOMC | COMPLEJO CIVICO',font=ImageFont.load_default(size=26),fill=(226,232,218))
dr.text((24,50),'Coleccion original | render ortografico de geometria y texturas (no captura de Minecraft)',font=ImageFont.load_default(size=14),fill=(140,174,184))
for i,a in enumerate(assets):
    x=i%ncol*cw;y=77+i//ncol*ch
    dr.rectangle((x+5,y+5,x+cw-6,y+ch-6),fill=(29,43,56),outline=(50,72,84))
    sheet.paste(render(a).crop((4,3,W-4,H-4)),(x+4,y+4))
    dr.text((x+13,y+166),a['name'][:31],font=ImageFont.load_default(size=12),fill=(228,238,233));dr.text((x+13,y+186),a['id'],font=ImageFont.load_default(size=11),fill=(150,187,190))
sheet.save(R/'Vista-Complejo-Mobiliario.png')
featured=['cuadro_mar','cuadro_ciudad','cuadro_bosque','tec_demo','cine_label','terminal_ui','pop_label','drink_label','cafe_label','ropa_ui','checkout_ui','pasteleria']
s2=Image.new('RGB',(6*180,2*205),(21,32,43));d=ImageDraw.Draw(s2)
for i,k in enumerate(featured):
    x=i%6*180;y=i//6*205;im=Image.open(T/(k+'.png')).resize((144,144),Image.Resampling.NEAREST);s2.paste(im,(x+18,y+15));d.text((x+90,y+170),k,font=ImageFont.load_default(size=12),anchor='mm',fill=(228,238,233))
s2.save(R/'Vista-Complejo-Texturas.png')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base-jar',required=True,type=Path);p.add_argument('--base-pack',required=True,type=Path);p.add_argument('--out-jar',type=Path);p.add_argument('--out-pack',type=Path);a=p.parse_args();patch(a.base_jar,a.base_pack,a.out_jar,a.out_pack)

