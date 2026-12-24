"""NekoMC CEL RELIC v08: cosmetic patch over locally installed v07 only."""
from pathlib import Path
import hashlib, json, zipfile, re, os, copy, tempfile, io, argparse, collections
import numpy as np
from PIL import Image
KIT=Path(__file__).parent
PREFIX='assets/minecraft/textures/item/'
TOOL_TYPES=('sword','pickaxe','axe','shovel','hoe')
# Original materials in distinct warm/cool color families. Dark pen outlining and wood handles are retained.
PALETTES={
 'wooden':((70,43,33),(156,98,57),(238,190,115)),
 'stone':((45,51,60),(117,127,137),(208,215,220)),
 'copper':((103,48,38),(218,116,69),(255,212,145)),
 'iron':((57,73,91),(158,181,207),(245,252,255)),
 'golden':((106,63,16),(227,175,46),(255,247,153)),
 'diamond':((20,80,94),(53,192,207),(198,255,248)),
 'netherite':((38,34,48),(94,83,114),(172,158,195)),
}
VENDING='assets/nekomc/textures/block/urban/vending_shelves_2x2.png'
BALANCED_SHA='61a73e3140fe15c91b2fb7397250765e3625f4689a56ff37b99140954d18ac4b'

def sha(file,algo='sha256'):
 h=hashlib.new(algo)
 with Path(file).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def decode(b):return Image.open(io.BytesIO(b)).convert('RGBA')
def encode(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def recolor(im, material):
 a=np.array(im,dtype=np.float32);rgb=a[:,:,:3];alpha=a[:,:,3];r,g,b=rgb.transpose(2,0,1)
 # The neutral cool-steel heads deliberately differ chromatically from brown grips.
 v=.2126*r+.7152*g+.0722*b
 head=(b-r>4)&(v>45)&(alpha>0)
 lo,mid,hi=np.array(PALETTES[material],dtype=np.float32)
 q=np.clip((v-53)/197,0,1);t=np.clip(q*2,0,1);u=np.clip(q*2-1,0,1)
 new=np.where((q<.5)[...,None],lo+(mid-lo)*t[...,None],mid+(hi-mid)*u[...,None])
 out=rgb.copy();out[head]=new[head];a[:,:,:3]=out
 a[:,:,:3][alpha==0]=0
 return Image.fromarray(np.uint8(np.round(a).clip(0,255)),'RGBA')
def fit_icon(master,old):
 # Preserve the existing native texture's normalized occupied space and diagonal grip anchor.
 # Only generated item sprite alpha is intentionally changed, never model or block geometry.
 w,h=old.size;assert w==h and w>=16
 target=max(64,w)
 box=old.getchannel('A').getbbox();assert box
 x0,y0,x1,y1=[round(n*target/w) for n in box];bw,bh=x1-x0,y1-y0
 new=master.resize((bw,bh),Image.Resampling.LANCZOS)
 result=Image.new('RGBA',(target,target));result.paste(new,(x0,y0))
 a=np.asarray(result.getchannel('A'));assert (a>32).sum()>target*target*.025 and a.max()==255
 assert result.getchannel('A').getbbox()==(x0,y0,x1,y1)
 return result

def patch(source,out,expected_sha=None,strict=True):
 source,out=Path(source),Path(out);assert source.resolve()!=out.resolve()
 if expected_sha:assert sha(source)==expected_sha,'El pack v07 no coincide; no se realiza ningun cambio.'
 mods={};report={}; masters={name:Image.open(KIT/'art/tools'/f'{name}.png').convert('RGBA') for name in (*TOOL_TYPES,'shears')}
 with zipfile.ZipFile(source) as src:
  assert src.testzip() is None;names=set(src.namelist());assert len(names)==len(src.namelist())
  for tier in PALETTES:
   for name in TOOL_TYPES:
    n=f'{PREFIX}{tier}_{name}.png'
    if n not in names:
     if strict:raise ValueError(f'Falta item nativo: {n}')
     continue
    assert n+'.mcmeta' not in names
    old=decode(src.read(n));new=fit_icon(recolor(masters[name],tier),old);mods[n]=encode(new)
    report[n]={'old':old.size,'new':new.size,'alpha':'original designed silhouette within prior bounding box'}
  n=PREFIX+'shears.png'
  if n in names:
   old=decode(src.read(n));new=fit_icon(masters['shears'],old);mods[n]=encode(new);report[n]={'old':old.size,'new':new.size,'alpha':'original designed silhouette within prior bounding box'}
  if strict:assert len(report)==36,len(report)
  if VENDING in names:
   old=decode(src.read(VENDING));w,h=old.size
   if strict:assert (w,h)==(148,112),(w,h)
   new=old.resize((((w+15)//16)*16,((h+15)//16)*16),Image.Resampling.LANCZOS)
   assert new.width%16==0 and new.height%16==0
   mods[VENDING]=encode(new);report[VENDING]={'old':old.size,'new':new.size,'reason':'restore level 4 mipmap compatibility across blocks atlas'}
   # Update an identical alias, if one is present, without touching unrelated assets.
   alias=VENDING.replace('/textures/block/','/textures/',1)
   if alias in names and src.read(alias)==src.read(VENDING):mods[alias]=mods[VENDING];report[alias]={'old':old.size,'new':new.size,'reason':'identical asset alias'}
  elif strict:raise ValueError('Falta el sprite de vending verificado')
  meta=json.loads(src.read('pack.mcmeta'));meta['pack']['description']='NekoMC CEL RELIC v08 | clean anime items + atlas mipmaps';mods['pack.mcmeta']=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode('utf-8')
  with tempfile.TemporaryDirectory(prefix='nekomc-v08-',dir=out.parent) as temp:
   candidate=Path(temp)/'candidate.zip'
   with zipfile.ZipFile(candidate,'w') as dst:
    for i in src.infolist():dst.writestr(copy.copy(i),mods.get(i.filename,src.read(i.filename)))
   with zipfile.ZipFile(candidate) as dst:
    assert dst.testzip() is None and set(dst.namelist())==names
    for n in names:
     assert dst.read(n)==mods.get(n,src.read(n)),n
     if n.startswith(('assets/minecraft/models/','assets/minecraft/blockstates/','assets/nekomc/models/','assets/nekomc/blockstates/')):assert dst.read(n)==src.read(n),n
     if n.endswith('.mcmeta') and n!='pack.mcmeta':assert dst.read(n)==src.read(n),n
   if out.exists():assert sha(out)==sha(candidate),'Existe un v08 distinto; se conserva el anterior'
   else:os.replace(candidate,out)
 return {'status':'PASS','pack_sha1':sha(out,'sha1'),'pack_sha256':sha(out),'source_pack_sha256':sha(source),'zip_size':out.stat().st_size,'tool_icons':sum(n.startswith(PREFIX) for n in report),'modified_assets':report,'native_blockstate_changes':0,'native_model_changes':0,'world_changes':0,'runtime_validation':'pending actual Minecraft session; mip level restoration predicted from dimensions'}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--profile',choices=('balanced','quality'),default='balanced');args=ap.parse_args();profile=args.profile
 root=Path.home()/'Downloads/NekoMC-Anime-Work';foundation=Path.home()/'Downloads/NekoMC-CleanFoundation-Work'
 source=root/f'NekoMC-Anime-Cinema-v07-{profile}.zip';q_old=json.loads((root/f'anime-cinema-v07-{profile}-qa.json').read_text(encoding='utf-8-sig'))
 assert q_old['status']=='PASS' and q_old['native_block_png']==1322 and q_old['native_model_changes']==0 and q_old['world_changes']==0
 assert sha(source)==q_old['pack_sha256'],'Hash v07 incorrecto'
 if profile=='balanced':assert sha(source)==BALANCED_SHA,'La base equilibrada no es la verificada'
 assert sha(foundation/'NekoMCCatalog-CleanFoundation-LAB.jar')==q_old['jar_sha256'],'Plugin base no coincide'
 out=root/f'NekoMC-Anime-Relic-v08-{profile}.zip';q=patch(source,out,expected_sha=q_old['pack_sha256']);qa=root/f'anime-relic-v08-{profile}-qa.json';q_old.update(q)
 launch=root/f'Iniciar-NekoMC-Relic-v08-{profile}.ps1';old=(root/f'Iniciar-NekoMC-Cinema-v07-{profile}.ps1').read_text(encoding='utf-8-sig')
 for before,after in [(source.name,out.name),(f'anime-cinema-v07-{profile}-qa.json',qa.name),('NEKOMC CEL CINEMA:','NEKOMC CEL RELIC:')]:
  assert before in old,before;old=old.replace(before,after)
 if launch.exists():assert launch.read_text(encoding='utf-8-sig')==old,'Lanzador v08 existente modificado'
 else:launch.write_text(old,encoding='utf-8')
 qa.write_text(json.dumps(q_old,indent=2),encoding='utf-8');print(json.dumps(q,indent=2))
if __name__=='__main__':main()
