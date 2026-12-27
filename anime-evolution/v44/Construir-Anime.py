# -*- coding: utf-8 -*-
"""Build the complete NekoMC anime v44 resource pack from original source art and a local, legally installed Java 26.4 client. Never changes the game or world."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, zipfile
ROOT=Path(__file__).resolve().parent
FOUNDATION=ROOT/'foundation'
FOUNDATION_SHA='0502496e7ceb695e1457bb6542d7d494d709aa264dc7ce5abac472abc58e79e4'
PLUGIN_SHA='d88c2201fb7d68b43786b193dd110dadedfed67c239c82a6b4e82d2079f629b4'
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 if not __debug__:raise RuntimeError("Run without -O/PYTHONOPTIMIZE; validation assertions are mandatory.")
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--minecraft-jar',type=Path,default=Path.home()/'AppData/Roaming/.minecraft/versions/26.4/26.4.jar');p.add_argument('--profile',choices=('balanced','quality'),default='balanced');p.add_argument('--output-dir',type=Path,default=ROOT/'output');args=p.parse_args()
 native=args.minecraft_jar.resolve(strict=True); outdir=args.output_dir.resolve();outdir.mkdir(parents=True,exist_ok=True)
 out=outdir/f'NekoMC-Cel-Circuit-v44-{args.profile}.zip';qa=outdir/f'anime-circuit-v44-{args.profile}-qa.json'
 if out.exists() or qa.exists():raise FileExistsError('Choose an empty output directory; no existing pack is overwritten.')
 assert digest(FOUNDATION/'NekoMC-CleanFoundation-LAB.zip')==FOUNDATION_SHA
 assert digest(FOUNDATION/'NekoMCCatalog-CleanFoundation-LAB.jar')==PLUGIN_SHA
 with zipfile.ZipFile(native) as j:
  native_blocks=[n for n in j.namelist() if n.startswith('assets/minecraft/textures/block/') and n.endswith('.png')];assert len(native_blocks)==1322, 'Expected Java 26.4 official client assets'
  assert all(n in j.namelist() for n in ('assets/minecraft/textures/item/copper_sword.png','assets/minecraft/textures/item/netherite_sword.png'))
 env=os.environ.copy();env['NEKOMC_FOUNDATION']=str(FOUNDATION);env['NEKOMC_NATIVE']=str(native);env['PYTHONDONTWRITEBYTECODE']='1'
 with tempfile.TemporaryDirectory(prefix='nekomc-anime-build-',dir=outdir) as t:
  tmp=Path(t);shutil.copytree(ROOT/'v02',tmp/'v02');basework=tmp/'v02'
  for script in ('build_anime_v02.py','build_anime_total_v02.py','build_creatures.py'):
   print('Building',script,flush=True);subprocess.run([sys.executable,'-B',str(basework/script)],cwd=basework,env=env,check=True)
  b=basework/'NekoMC-Anime-Total-v02.zip';m=basework/'NekoMC-Anime-Creatures-Overlay.zip';q0=json.loads((basework/'anime-total-qa.json').read_text(encoding='utf-8'));qm=json.loads((basework/'creatures-qa.json').read_text(encoding='utf-8'))
  assert q0['status']=='PASS' and q0['native_block_png']==1322 and q0['pack_sha256']==digest(b)
  assert qm['status']=='PASS' and qm['mob_textures']==426 and qm['alpha_exact'] and qm['zip_sha256']==digest(m)
  sys.path.insert(0,str(ROOT/'v07'));import build_ink
  build_ink.MOB_SHA=digest(m)
  v07=tmp/f'v07-{args.profile}.zip';q7=build_ink.build(b,native,m,v07,args.profile,expected_base=digest(b),expected_count=1322,strict=True)
  assert q7['status']=='PASS' and q7['creature_textures']==444 and q7['pack_sha256']==digest(v07)
  sys.path.insert(0,str(ROOT/'v08'));import build_v08
  v08=tmp/'v08.zip';q8=build_v08.patch(v07,v08,expected_sha=digest(v07),strict=True);q0.update(q7);q0.update(q8)
  assert q8['tool_icons']==36 and q8['pack_sha256']==digest(v08)
  sys.path.insert(0,str(ROOT/'v09'));import build_v09
  v09=tmp/'v09.zip';q9=build_v09.patch(v08,v09,expected_sha=digest(v08));q0.update(q9)
  assert q9['menu_icons']==90 and q9['pack_sha256']==digest(v09)
  sys.path.insert(0,str(ROOT/'v10'));import build_v10
  v10=tmp/'v10.zip';q10=build_v10.apply(v09,native,v10,expected_sha=digest(v09));q0.update(q10)
  assert q10['armor_icons']==24 and q10['equipment_layers']==28 and q10['pack_sha256']==digest(v10)
  sys.path.insert(0,str(ROOT/'v14'));import build_v14
  v14=tmp/'v14.zip';q14=build_v14.apply(v10,native,v14,expected_sha=digest(v10));q0.update(q14)
  assert q14['gear_icons']==12 and q14['equipment_layers']==11 and q14['pack_sha256']==digest(v14)
  sys.path.insert(0,str(ROOT/'v16'));import build_v16
  v16=tmp/'v16.zip';q16=build_v16.apply(v14,native,v16,expected_sha=digest(v14));q0.update(q16)
  assert q16['food_icons']==17 and q16['pack_sha256']==digest(v16)
  sys.path.insert(0,str(ROOT/'v18'));import build_v18
  v18=tmp/'v18.zip';q18=build_v18.apply(v16,native,v18,expected_sha=digest(v16));q0.update(q18)
  assert q18['bistro_icons']==22 and q18['pack_sha256']==digest(v18)
  sys.path.insert(0,str(ROOT/'v19'));import build_v19
  v19=tmp/'v19.zip';q19=build_v19.apply(v18,native,v19,expected_sha=digest(v18));q0.update(q19)
  assert q19['ambient_leaf_sprites']==48 and q19['particle_families']==6 and q19['pack_sha256']==digest(v19)
  sys.path.insert(0,str(ROOT/'v21'));import build_v21
  v21=tmp/'v21.zip';q21=build_v21.apply(v19,native,v21,expected_sha=digest(v19));q0.update(q21)
  assert q21['corrected_axes']==7 and q21['corrected_hoes']==7 and q21['binary_alpha_tools']==36 and q21['pack_sha256']==digest(v21)
  sys.path.insert(0,str(ROOT/'v22'));import build_v22
  v22=tmp/'v22.zip';q22=build_v22.apply(v21,native,v22,expected_sha=digest(v21));q0.update(q22)
  assert q22['native_slab_states_preserved']==5 and q22['native_blockstate_overrides_added']==1 and q22['pack_sha256']==digest(v22)
  sys.path.insert(0,str(ROOT/'v23'));import build_v23
  v23=tmp/'v23.zip';q23=build_v23.apply(v22,native,v23,expected_sha=digest(v22));q0.update(q23)
  assert q23['original_textures']==36 and q23['road_binding_preserved'] and q23['glass_alpha_exact'] and q23['pack_sha256']==digest(v23)
  sys.path.insert(0,str(ROOT/'v24'));import build_v24
  v24=tmp/'v24.zip';q24=build_v24.apply(v23,native,v24,expected_sha=digest(v23));q0.update(q24)
  assert q24['original_textures']==28 and q24['water_animated_frames']==64 and q24['overlay_alpha_exact'] and q24['pack_sha256']==digest(v24)
  sys.path.insert(0,str(ROOT/'v25'));import build_v25
  v25=tmp/'v25.zip';q25=build_v25.apply(v24,ROOT/'v25/mobiliario/Complejo-Mobiliario-Overlay.zip',ROOT/'v25/vestuario/NekoMC-Vestuario-v01-Assets.zip',v25,expected_sha=digest(v24));q0.update(q25)
  assert q25['original_additions']==200 and q25['native_changes']==0 and q25['pack_sha256']==digest(v25)
  sys.path.insert(0,str(ROOT/'v26'));import build_v26
  v26=tmp/'v26.zip';q26=build_v26.apply(v25,native,v26);q0.update(q26)
  assert q26['reference_audit_after']['missing_or_outside_atlas']==0 and q26['candidate_sha256']==digest(v26)
  sys.path.insert(0,str(ROOT/'v27'));import build_v27
  v27=tmp/'v27.zip';q27=build_v27.apply(v26,native,v27,expected_sha=digest(v26));q0.update(q27)
  assert q27['mineral_icons']==24 and q27['changed_entries']==25 and q27['pack_sha256']==digest(v27)
  sys.path.insert(0,str(ROOT/'v28'));import build_v28
  v28=tmp/'v28.zip';q28=build_v28.apply(v27,native,v28,expected_sha=digest(v27));q0.update(q28)
  assert q28['architecture_textures']==24 and q28['changed_entries']==25 and q28['pack_sha256']==digest(v28)
  sys.path.insert(0,str(ROOT/'v29'));import build_v29
  v29=tmp/'v29.zip';q29=build_v29.apply(v28,native,v29,expected_sha=digest(v28));q0.update(q29)
  assert q29['harvest_textures']==22 and q29['item_icons']==11 and q29['crop_stages']==11 and q29['changed_entries']==23 and q29['pack_sha256']==digest(v29)
  sys.path.insert(0,str(ROOT/'v30'));import build_v30
  v30=tmp/'v30.zip';q30=build_v30.apply(v29,native,v30,expected_sha=digest(v29));q0.update(q30)
  assert q30['archive_icons']==17 and q30['changed_entries']==18 and q30['pack_sha256']==digest(v30)
  sys.path.insert(0,str(ROOT/'v31'));import build_v31
  v31=tmp/'v31.zip';q31=build_v31.apply(v30,native,v31,expected_sha=digest(v30));q0.update(q31)
  assert q31['particle_changes']==26 and q31['stadium_additions']==82 and q31['total_entries']==12574 and q31['pack_sha256']==digest(v31)
  sys.path.insert(0,str(ROOT/'v32'));import build_v32
  v32=tmp/'v32.zip';q32=build_v32.apply(v31,native,v32,expected_sha=digest(v31));q0.update(q32)
  assert q32['flowers']==14 and q32['changed_entries']==15 and q32['total_entries']==12574 and q32['pack_sha256']==digest(v32)
  sys.path.insert(0,str(ROOT/'v33'));import build_v33
  v33=tmp/'v33.zip';q33=build_v33.apply(v32,native,v33,expected_sha=digest(v32));q0.update(q33)
  assert q33['dye_icons']==16 and q33['changed_entries']==17 and q33['total_entries']==12574 and q33['pack_sha256']==digest(v33)
  sys.path.insert(0,str(ROOT/'v34'));import build_v34
  v34=tmp/'v34.zip';q34=build_v34.apply(v33,native,v34,expected_sha=digest(v33));q0.update(q34)
  assert q34['textures']==8 and q34['animated']==2 and q34['changed_entries']==9 and q34['total_entries']==12574 and q34['pack_sha256']==digest(v34)
  sys.path.insert(0,str(ROOT/'v35'));import build_v35
  v35=tmp/'v35.zip';q35=build_v35.apply(v34,native,v35,expected_sha=digest(v34));q0.update(q35)
  assert q35['everyday_icons']==13 and q35['changed_entries']==14 and q35['total_entries']==12574 and q35['pack_sha256']==digest(v35)
  sys.path.insert(0,str(ROOT/'v36'));import build_v36
  v36=tmp/'v36.zip'
  q36=build_v36.apply(v35,native,v36,expected_sha=digest(v35));q0.update(q36)
  assert q36['leaves']==14 and q36['rgb_originals']==14 and q36['exact_alpha']==14 and q36['changed_entries']==15 and q36['total_entries']==12574 and q36['pack_sha256']==digest(v36)
  atlas36=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v36),'--client',str(native),'--overlay',str(ROOT/'v36/CEL-CANOPY-v36-Original-RGB.zip')],capture_output=True,text=True,check=True)
  q_atlas36=json.loads(atlas36.stdout);assert q_atlas36['error_count']==0 and q_atlas36['effective_custom_target_dependencies']==0 and q_atlas36['pack_sha256']==digest(v36)
  q0['atlas_v36']=q_atlas36
  sys.path.insert(0,str(ROOT/'v37'));import build_v37
  v37=tmp/'v37.zip'
  q37=build_v37.apply(v36,native,v37,expected_sha=digest(v36));q0.update(q37)
  assert q37['bark_textures']==20 and q37['opaque_exact']==20 and q37['changed_entries']==21 and q37['pack_sha256']==digest(v37)
  atlas37=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v37),'--client',str(native),'--overlay',str(ROOT/'v37/CEL-BARK-v37-Original.zip')],capture_output=True,text=True,check=True)
  q_atlas37=json.loads(atlas37.stdout);assert q_atlas37['error_count']==0 and q_atlas37['effective_custom_target_dependencies']==0 and q_atlas37['pack_sha256']==digest(v37)
  q0['atlas_v37']=q_atlas37
  sys.path.insert(0,str(ROOT/'v38'));import build_v38
  v38=tmp/'v38.zip'
  q38=build_v38.apply(v37,native,v38,expected_sha=digest(v37));q0.update(q38)
  assert q38['navigation_frames']==64 and q38['changed_entries']==65 and q38['total_entries']==12574 and q38['pack_sha256']==digest(v38)
  atlas=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v38),'--client',str(native),'--overlay',str(ROOT/'v38/CEL-NAVIGATOR-v38-Original.zip')],capture_output=True,text=True,check=True)
  q_atlas=json.loads(atlas.stdout);assert q_atlas['error_count']==0 and q_atlas['effective_custom_target_dependencies']==0 and q_atlas['pack_sha256']==digest(v38)
  q0['atlas_v38']=q_atlas
  sys.path.insert(0,str(ROOT/'v39'));import build_v39
  v39=tmp/'v39.zip'
  q39=build_v39.apply(v38,native,v39,expected_sha=digest(v38));q0.update(q39)
  assert q39['clock_frames']==64 and q39['changed_entries']==65 and q39['total_entries']==12574 and q39['pack_sha256']==digest(v39)
  atlas39=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v39),'--client',str(native),'--overlay',str(ROOT/'v39/CEL-HOROLOGE-v39-Original.zip')],capture_output=True,text=True,check=True)
  q_atlas39=json.loads(atlas39.stdout);assert q_atlas39['error_count']==0 and q_atlas39['effective_custom_target_dependencies']==0 and q_atlas39['pack_sha256']==digest(v39)
  q0['atlas_v39']=q_atlas39
  sys.path.insert(0,str(ROOT/'v40'));import build_v40
  v40=tmp/'v40.zip'
  q40=build_v40.apply(v39,native,v40,expected_sha=digest(v39));q0.update(q40)
  assert q40['rail_textures']==8 and q40['exact_alpha']==8 and q40['changed_entries']==9 and q40['total_entries']==12574 and q40['pack_sha256']==digest(v40)
  atlas40=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v40),'--client',str(native),'--overlay',str(ROOT/'v40/CEL-TRANSIT-v40-Original-RGB.zip')],capture_output=True,text=True,check=True)
  q_atlas40=json.loads(atlas40.stdout);assert q_atlas40['error_count']==0 and q_atlas40['effective_custom_target_dependencies']==0 and q_atlas40['pack_sha256']==digest(v40)
  q0['atlas_v40']=q_atlas40
  sys.path.insert(0,str(ROOT/'v41'));import build_v41
  v41=tmp/"v41.zip"
  q41=build_v41.apply(v40,native,v41,expected_sha=digest(v40));q0.update(q41)
  assert q41['glazed_textures']==16 and q41['mosaics']==15 and q41['changed_entries']==17 and q41['total_entries']==12574 and q41['pack_sha256']==digest(v41)
  atlas41=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v41),'--client',str(native),'--overlay',str(ROOT/'v41/CEL-FAIENCE-v41-Original.zip')],capture_output=True,text=True,check=True)
  q_atlas41=json.loads(atlas41.stdout);assert q_atlas41['error_count']==0 and q_atlas41['effective_custom_target_dependencies']==0 and q_atlas41['pack_sha256']==digest(v41)
  q0['atlas_v41']=q_atlas41
  sys.path.insert(0,str(ROOT/'v42'));import build_v42
  v42=tmp/"v42.zip"
  q42=build_v42.apply(v41,native,v42,expected_sha=digest(v41));q0.update(q42)
  assert q42['candle_textures']==51 and q42['exact_block_alpha']==34 and q42['changed_entries']==52 and q42['total_entries']==12574 and q42['pack_sha256']==digest(v42)
  atlas42=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v42),'--client',str(native),'--overlay',str(ROOT/'v42/CEL-WAX-v42-Original.zip')],capture_output=True,text=True,check=True)
  q_atlas42=json.loads(atlas42.stdout);assert q_atlas42['error_count']==0 and q_atlas42['effective_custom_target_dependencies']==0 and q_atlas42['pack_sha256']==digest(v42)
  q0['atlas_v42']=q_atlas42
  sys.path.insert(0,str(ROOT/'v43'));import build_v43
  v43=tmp/'v43.zip'
  q43=build_v43.apply(v42,native,v43,expected_sha=digest(v42));q0.update(q43)
  assert q43['lamp_textures']==11 and q43['exact_opaque']==11 and q43['sea_frames']==5 and q43['changed_entries']==12 and q43['total_entries']==12574 and q43['pack_sha256']==digest(v43)
  atlas43=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(v43),'--client',str(native),'--overlay',str(ROOT/'v43/CEL-AURA-v43-Original.zip')],capture_output=True,text=True,check=True)
  q_atlas43=json.loads(atlas43.stdout);assert q_atlas43['error_count']==0 and q_atlas43['effective_custom_target_dependencies']==0 and q_atlas43['pack_sha256']==digest(v43)
  q0['atlas_v43']=q_atlas43
  sys.path.insert(0,str(ROOT/'v44'));import build_v44
  staged_pack=tmp/out.name;staged_qa=tmp/qa.name
  q44=build_v44.apply(v43,native,staged_pack,expected_sha=digest(v43));q0.update(q44)
  assert q44['copper_bulb_textures']==16 and q44['native_definitions']==32 and q44['state_dispatches']==32 and q44['exact_opaque']==16 and q44['changed_entries']==17 and q44['total_entries']==12574 and q44['pack_sha256']==digest(staged_pack)
  atlas44=subprocess.run([sys.executable,'-B',str(ROOT/'v36/dependencies/Verificar-Dependencias.py'),'--pack',str(staged_pack),'--client',str(native),'--overlay',str(ROOT/'v44/CEL-CIRCUIT-v44-Original.zip')],capture_output=True,text=True,check=True)
  q_atlas44=json.loads(atlas44.stdout);assert q_atlas44['error_count']==0 and q_atlas44['effective_custom_target_dependencies']==0 and q_atlas44['pack_sha256']==digest(staged_pack)
  q0['atlas_v44']=q_atlas44
  q0['pack_sha256']=q44['pack_sha256'];q0['pack_sha1']=q44['pack_sha1']
  q0['builder']='public source bundle';q0['profile']=args.profile;q0['runtime_validation']='pending Minecraft; build checked'
  staged_qa.write_text(json.dumps(q0,indent=2),encoding='utf-8')
  sys.path.insert(0,str(ROOT/'v33/delivery'));from delivery_guard import publish_validated
  publish_validated(staged_pack,staged_qa,out,qa,atlas_key='atlas_v44')
 print('PASS:',out,'SHA256',digest(out),flush=True)
if __name__=='__main__':main()
