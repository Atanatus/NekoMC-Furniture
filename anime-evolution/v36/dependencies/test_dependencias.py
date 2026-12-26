import importlib.util,io,json,unittest,zipfile
from pathlib import Path
s=importlib.util.spec_from_file_location('dep',Path(__file__).with_name('Verificar-Dependencias.py'));d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
PNG=b'\x89PNG\r\n\x1a\n';TARGET='minecraft:item/bucket';TEX='assets/minecraft/textures/item/bucket.png'
def zfiles(files):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w') as z:
  for n,v in files.items():z.writestr(n,v if isinstance(v,bytes) else json.dumps(v))
 return zipfile.ZipFile(b)
def model(id):return 'assets/nekomc/models/'+id+'.json'
def item(id):return 'assets/nekomc/items/'+id+'.json'
def audit(f,v=None):
 a={f'assets/minecraft/atlases/{name}.json':{'sources':[{'type':'minecraft:directory','prefix':folder+'/','source':folder}]} for name,folder in [('blocks','block'),('items','item')]};a[TEX]=PNG
 with zfiles(f) as p,zfiles(a|(v or {})) as n:
  q=d.DependencyAudit(d.a.Resources(p,n),{TARGET});r=q.run();return r,q.hits
class Test(unittest.TestCase):
 def test_no_dependency(self):
  r,h=audit({model('item/a'):{'parent':'builtin/generated','textures':{'layer0':'nekomc:item/a'}},'assets/nekomc/textures/item/a.png':PNG});self.assertEqual(r['error_count'],0);self.assertEqual(h,set())
 def test_inherited_dependency(self):
  r,h=audit({model('item/a'):{'parent':'minecraft:item/bucket'}},{'assets/minecraft/models/item/bucket.json':{'parent':'builtin/generated','textures':{'layer0':'item/bucket'}}});self.assertEqual(r['error_count'],0);self.assertEqual(h,{('nekomc:item/a',TARGET)})
 def test_nested_alias_and_sprite_object(self):
  r,h=audit({model('item/a'):{'parent':'builtin/generated','textures':{'layer0':'#a','a':'#b','b':{'sprite':'minecraft:item/bucket'}}}});self.assertEqual(r['error_count'],0);self.assertEqual(h,{('nekomc:item/a',TARGET)})
 def test_custom_definition_uses_native_model(self):
  r,h=audit({item('a'):{'model':{'type':'minecraft:condition','on_true':{'type':'minecraft:model','model':'minecraft:item/bucket'},'on_false':{'type':'minecraft:empty'}}}},{'assets/minecraft/models/item/bucket.json':{'parent':'builtin/generated','textures':{'layer0':'item/bucket'}}});self.assertEqual(r['error_count'],0);self.assertEqual(h,{('minecraft:item/bucket',TARGET)})
 def test_overlay_scope(self):
  with zfiles({TEX:PNG}) as z:self.assertEqual(d.target_ids(z,{TEX}),{TARGET})
  with zfiles({'assets/nekomc/textures/item/bucket.png':PNG}) as z:
   with self.assertRaises(ValueError):d.target_ids(z,{TEX})
 def test_atlas_error_not_pass(self):
  r,h=audit({model('item/a'):{'parent':'builtin/generated','textures':{'layer0':'nekomc:item/missing'}}});self.assertGreater(r['error_count'],0);self.assertEqual(h,set())
 def test_native_block_targets(self):
  block='assets/minecraft/textures/block/oak_leaves.png'
  with zfiles({block:PNG,TEX:PNG}) as z:self.assertEqual(d.target_ids(z,{TEX,block}),{TARGET,'minecraft:block/oak_leaves'})
  with zfiles({block:PNG}) as z:
   with self.assertRaises(ValueError):d.target_ids(z,{TEX})
 def test_effective_block_dependency(self):
  block='assets/minecraft/textures/block/oak_leaves.png';t='minecraft:block/oak_leaves'
  a={f'assets/minecraft/atlases/{name}.json':{'sources':[{'type':'minecraft:directory','prefix':folder+'/','source':folder}]} for name,folder in [('blocks','block'),('items','item')]}
  a[block]=PNG;a['assets/minecraft/models/block/oak_leaves.json']={'textures':{'particle':t,'all':t},'elements':[{'faces':{'up':{'texture':'#all'}}}]}
  with zfiles({model('block/a'):{'parent':'minecraft:block/oak_leaves'}}) as p,zfiles(a) as n:
   q=d.DependencyAudit(d.a.Resources(p,n),{t});r=q.run()
   self.assertEqual(r['error_count'],0);self.assertEqual(q.hits,{('nekomc:block/a',t)})
if __name__=='__main__':unittest.main()
