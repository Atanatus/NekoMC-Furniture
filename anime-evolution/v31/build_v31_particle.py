"""CEL PARTICLE v31: fix only the 26 missing particle texture aliases."""
from pathlib import Path
import argparse, copy, hashlib, json, zipfile

PREFIX='assets/nekomc/models/block/complex/'
ALIASES={'cafe_barra':'walnut','cafe_mesa':'walnut','cafe_taza':'graphite','cafe_vitrina':'white','cine_butaca':'wine','cine_mostrador':'walnut','cine_palomitas':'cream','cine_pantalla_borde':'ink','cine_pantalla_modulo':'screen_blank','cine_proyector':'white','cine_refresco':'white','cine_terminal':'graphite','galeria_cuadro_bosque':'walnut','galeria_cuadro_ciudad':'walnut','galeria_cuadro_mar':'walnut','hiper_carrito':'steel','ropa_maniqui':'beige','ropa_perchero':'steel','ropa_probador':'cloth','ropa_terminal':'white','super_caja':'slate','super_estante':'white','super_expositor':'walnut','super_nevera':'steel','tec_consola':'graphite','tec_tv':'graphite'}
PNG_HEADER=b'\x89PNG\r\n\x1a\n'
def require(v,msg):
    if not v:raise ValueError(msg)
def digest(path,alg='sha256'):
    h=hashlib.new(alg)
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
    return h.hexdigest()
def unique(z):
    names=z.namelist();require(len(set(names))==len(names),'Duplicate ZIP entries');return set(names)
def resolved(t,ref):
    visited=set()
    while ref.startswith('#'):
        key=ref[1:];require(key in t and key not in visited,'Unresolved or recursive texture alias: '+ref);visited.add(key);ref=t[key]
    namespace,path=ref.split(':',1) if ':' in ref else ('minecraft',ref)
    require(path.startswith('block/'),'Not a block atlas texture: '+ref)
    return f'assets/{namespace}/textures/{path}.png'
def write_preview(qa,preview):
    # Informational sheet only, not a game screenshot. Optional dependency.
    from PIL import Image,ImageDraw
    image=Image.new('RGB',(850,820),'#182228');d=ImageDraw.Draw(image)
    d.text((24,20),'CEL PARTICLE v31 | 26 verified texture references',fill='#e8f4f3')
    for i,check in enumerate(qa['checks']):
        y=56+i*28;d.rectangle((24,y,36,y+12),fill='#79c9a5');d.text((48,y),check['model']+'   ->   '+check['alias'],fill='#f0f3f4')
    image.save(preview)
def apply(source,native,out,expected_sha=None,preview=None):
    source,native,out=map(Path,(source,native,out));require(not out.exists() and out.resolve()!=source.resolve() and out.resolve()!=native.resolve(),'Refusing overwrite or in-place patch')
    if preview:require(not Path(preview).exists() and Path(preview).resolve() not in {source.resolve(),native.resolve(),out.resolve()},'Preview must be a fresh separate path')
    original=digest(source)
    if expected_sha:require(original==expected_sha.lower(),'Source SHA-256 mismatch')
    models={PREFIX+n+'.json':a for n,a in ALIASES.items()};checks=[];repl={}
    with zipfile.ZipFile(native) as n:
        require(json.loads(n.read('assets/minecraft/models/block/cube_all.json'))['textures']['particle']=='#all','Unexpected native particle convention')
        atlas=json.loads(n.read('assets/minecraft/atlases/blocks.json'))['sources']
        require(any(s.get('type')=='minecraft:directory' and s.get('prefix')=='block/' and s.get('source')=='block' for s in atlas),'Unexpected native block atlas')
        native_names=unique(n)
        with zipfile.ZipFile(source) as s:
            names=unique(s);require(set(p for p in names if p.startswith(PREFIX) and p.endswith('.json'))==set(models),'Complex model set differs; refusing broad repair')
            if 'assets/minecraft/atlases/blocks.json' in names:require(json.loads(s.read('assets/minecraft/atlases/blocks.json'))=={'sources':atlas},'Source overrides block atlas; review before proceeding')
            def check_png(path):
                require(path in names or path in native_names,'Texture file absent: '+path)
                data=s.read(path) if path in names else n.read(path);require(data.startswith(PNG_HEADER),'Non-PNG texture: '+path)
            for path,alias in sorted(models.items()):
                old=json.loads(s.read(path));tex=old['textures'];require('particle' not in tex and alias in tex,'Model already patched or alias changed: '+path)
                for ref in tex.values():check_png(resolved(tex,ref))
                faces=[face['texture'] for element in old['elements'] for face in element['faces'].values()]
                for ref in faces:check_png(resolved(tex,ref))
                tex['particle']='#'+alias;png=resolved(tex,'#particle');check_png(png)
                repl[path]=(json.dumps(old,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
                checks.append({'model':Path(path).stem,'alias':'#'+alias,'texture':png,'resolved_face_refs':len(faces)})
            with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
                for i in s.infolist():z.writestr(copy.copy(i),repl[i.filename] if i.filename in repl else s.read(i.filename))
            with zipfile.ZipFile(out) as z:
                require(z.namelist()==s.namelist() and z.testzip() is None,'ZIP inventory or CRC failure')
                changed={p for p in names if s.read(p)!=z.read(p)}
                require(changed==set(models),'Unexpected changed entries')
                for p in changed:
                    old=json.loads(s.read(p));new=json.loads(z.read(p));require(new['textures'].pop('particle')=='#'+models[p] and old==new,'Semantic difference beyond particle: '+p)
    qa={'status':'PASS_OFFLINE','version':31,'source_sha256':original,'pack_sha256':digest(out),'pack_sha1':digest(out,'sha1'),'changed_entries':26,'other_entries_unchanged':len(names)-26,'total_entries':len(names),'faces_resolved':sum(i['resolved_face_refs'] for i in checks),'metadata_changed':0,'native_models_changed':0,'atlas_changed':0,'world_changes':0,'runtime_validation':'pending Minecraft','checks':checks}
    if preview:write_preview(qa,preview)
    return qa
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--expected-sha');p.add_argument('--preview',type=Path);a=p.parse_args();require(not a.qa.exists(),'Refusing to overwrite QA');q=apply(a.source,a.native,a.out,a.expected_sha,a.preview);a.qa.write_text(json.dumps(q,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in q.items() if k!='checks'}))
