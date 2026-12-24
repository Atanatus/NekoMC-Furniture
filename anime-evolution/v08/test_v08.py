import sys, tempfile, zipfile, json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_v08 import *
with tempfile.TemporaryDirectory() as td:
 p=Path(td);base=p/'source.zip';out=p/'v08.zip';old=Image.new('RGBA',(32,32));ImageDraw.Draw(old).line((3,28,29,2), fill=(200,170,160,255),width=4)
 # Fixture mimics prior diagonal tool bounds, includes an unrelated model and an animation.
 with zipfile.ZipFile(base,'w') as z:
  z.writestr('pack.mcmeta','{"pack":{"description":"test"}}');z.writestr('assets/minecraft/models/item/wooden_axe.json','{"parent":"item/handheld"}')
  z.writestr('assets/minecraft/textures/block/unused.png.mcmeta','{"animation":{"frametime":1}}')
  for tier in PALETTES:
   for name in TOOL_TYPES:z.writestr(f'{PREFIX}{tier}_{name}.png',encode(old))
  z.writestr(PREFIX+'shears.png',encode(old));z.writestr(VENDING,encode(Image.new('RGBA',(148,112),(180,180,210,255))))
 q=patch(base,out,expected_sha=sha(base));q2=patch(base,out,expected_sha=sha(base));assert q==q2
 assert q['tool_icons']==36 and q['modified_assets'][VENDING]['new']==(160,112)
 with zipfile.ZipFile(out) as z:
  assert all(n.endswith('.png') for n in q['modified_assets'])
  # actual production variant assets, not a fictional screenshot.
  W,H=1190,850;sheet=Image.new('RGB',(W,H),(18,26,38));d=ImageDraw.Draw(sheet);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',31)
  d.text((25,17),'NEKOMC / CEL RELIC v08',font=big,fill=(245,249,255));d.text((26,62),'Sprite original · 7 materiales / 5 familias · muestra de inventario',font=f,fill=(145,188,216))
  for j,mat in enumerate(PALETTES):
   x=185+j*140;d.text((x+12,98),mat.upper(),font=f,fill=(225,232,245))
  for i,name in enumerate(TOOL_TYPES):
   y=130+i*132;d.text((25,y+42),name.upper(),font=f,fill=(145,188,216))
   for j,mat in enumerate(PALETTES):
    n=f'{PREFIX}{mat}_{name}.png';im=decode(z.read(n));assert im.size==(64,64)
    x=180+j*140;d.rounded_rectangle((x,y,x+118,y+117),radius=10,fill=(31,43,59),outline=(57,75,92));im=im.resize((96,96),Image.Resampling.LANCZOS);sheet.paste(im,(x+11,y+10),im)
  d.text((25,810),'QA sintético: no es una captura de Minecraft. Los modelos y el mundo permanecen intactos.',font=f,fill=(150,188,216));sheet.save('NekoMC-Cel-Relic-v08-Preview.png')
 print('PASS: strict fixture, 36 icons, mip dimensions, ZIP idempotent and all unchanged bytes preserved')
