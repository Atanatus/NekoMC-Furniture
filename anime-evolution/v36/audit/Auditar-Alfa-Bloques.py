"""Read-only diagnostic of native block texture opacity/UV aspect; not a geometry test."""
import argparse, collections, hashlib, io, json, zipfile
from pathlib import Path
from PIL import Image, ImageChops
PREFIX='assets/minecraft/textures/block/'

def digest(path, algorithm):
 h=hashlib.new(algorithm)
 with Path(path).open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()

def alpha_compare(native, current):
 with Image.open(io.BytesIO(native)) as a, Image.open(io.BytesIO(current)) as b:
  a=a.convert('RGBA');b=b.convert('RGBA');aa=a.getchannel('A');bb=b.getchannel('A')
  opaque=aa.getextrema()==(255,255)
  return {'native_opaque':opaque,'opaque_to_transparent':opaque and bb.getextrema()!=(255,255),
          'alpha_exact_nearest':ImageChops.difference(aa.resize(b.size,Image.Resampling.NEAREST),bb).getbbox() is None,
          'aspect_ratio_changed':a.width*b.height!=a.height*b.width}

def audit(native, current):
 nn=native.namelist();cn=current.namelist()
 if len(nn)!=len(set(nn)) or len(cn)!=len(set(cn)):raise ValueError('duplicate ZIP entries')
 targets=sorted(x for x in nn if x.startswith(PREFIX) and x.endswith('.png'));present=set(cn);count=collections.Counter();details={k:[] for k in ('missing','opaque_to_transparent','alpha_different_vs_nearest','aspect_ratio_changed')}
 for x in targets:
  if x not in present:details['missing'].append(x);continue
  q=alpha_compare(native.read(x),current.read(x));count['present']+=1
  count['native_opaque' if q['native_opaque'] else 'native_alpha_textures']+=1
  if q['opaque_to_transparent']:details['opaque_to_transparent'].append(x)
  if not q['native_opaque']:
   if q['alpha_exact_nearest']:count['alpha_exact_nearest']+=1
   else:details['alpha_different_vs_nearest'].append(x)
  if q['aspect_ratio_changed']:details['aspect_ratio_changed'].append(x)
 return {'status':'REVIEW_REQUIRED' if details['missing'] or details['opaque_to_transparent'] or details['aspect_ratio_changed'] else 'PASS_OPAQUE_ASPECT_ONLY',
         'native_block_texture_count':len(targets),'counts':{**dict(count),**{k:len(v) for k,v in details.items()}},'details':details,
         'runtime_visual':'not evaluated; alpha changes do not imply holes in geometry'}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--client',required=True,type=Path);p.add_argument('--pack',required=True,type=Path);p.add_argument('--expected-client-sha1',required=True);p.add_argument('--expected-pack-sha256',required=True);a=p.parse_args()
 try:
  if digest(a.client,'sha1')!=a.expected_client_sha1.lower() or digest(a.pack,'sha256')!=a.expected_pack_sha256.lower():raise ValueError('input hash differs from pinned versions')
  with zipfile.ZipFile(a.client) as n,zipfile.ZipFile(a.pack) as c:r=audit(n,c)
  r.update(client_sha1=a.expected_client_sha1.lower(),pack_sha256=a.expected_pack_sha256.lower());print(json.dumps(r,indent=2));return 1 if r['status']=='REVIEW_REQUIRED' else 0
 except (OSError,ValueError,zipfile.BadZipFile) as e:
  print(json.dumps({'status':'REJECTED','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
