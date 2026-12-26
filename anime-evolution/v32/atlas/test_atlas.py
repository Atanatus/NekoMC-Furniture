import importlib.util,io,json,unittest,zipfile
from pathlib import Path
spec=importlib.util.spec_from_file_location('atlas',Path(__file__).with_name('Verificar-Atlas.py'))
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
PNG=b'\x89PNG\r\n\x1a\n'
def zfiles(files):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for k,v in files.items():z.writestr(k,v if isinstance(v,bytes) else json.dumps(v))
    return zipfile.ZipFile(b)
def atlasfiles():
    return {f'assets/minecraft/atlases/{name}.json':{'sources':[{'type':'minecraft:directory','prefix':folder+'/','source':folder}]} for name,folder in [('blocks','block'),('items','item')]}
def model(id):return 'assets/nekomc/models/'+id+'.json'
def texture(id):return 'assets/nekomc/textures/'+id+'.png'
def item(id):return 'assets/nekomc/items/'+id+'.json'
def mesh(t,particle=True):
    return {'textures':{'all':t,**({'particle':'#all'} if particle else {})},'elements':[{'faces':{'up':{'texture':'#all'}}}]}
def audit(f,v=None):
    with zfiles(f) as p,zfiles(atlasfiles()| (v or {})) as vanilla:return a.Audit(a.Resources(p,vanilla)).run()
class Test(unittest.TestCase):
    def codes(self,f,v=None):return {e['code'] for e in audit(f,v)['errors']}
    def test_valid(self):self.assertEqual(self.codes({model('block/a'):mesh('nekomc:block/a'),texture('block/a'):PNG}),set())
    def test_missing(self):self.assertEqual(self.codes({model('block/a'):mesh('nekomc:block/a')}),{'missing_png'})
    def test_outside_atlas_dedup(self):
        f={model('item/a'):mesh('nekomc:outside/a'),texture('outside/a'):PNG,item('a'):{'model':{'type':'minecraft:model','model':'nekomc:item/a'}}}
        r=audit(f);self.assertEqual(r['error_count'],1);self.assertEqual(r['errors'][0]['code'],'outside_atlas')
    def test_alias_cycle(self):
        f={model('block/a'):mesh('#other')};f[model('block/a')]['textures']['other']='#all'
        self.assertEqual(self.codes(f),{'texture_resolution'})
    def test_missing_alias(self):self.assertEqual(self.codes({model('block/a'):mesh('#missing')}),{'texture_resolution'})
    def test_inheritance(self):
        v={'assets/minecraft/models/block/template.json':mesh('#leaf')}
        f={model('block/a'):{'parent':'minecraft:block/template','textures':{'leaf':'nekomc:block/leaf'}},texture('block/leaf'):PNG}
        self.assertEqual(self.codes(f,v),set())
    def test_parent_cycle(self):self.assertEqual(self.codes({model('block/a'):{'parent':'nekomc:block/b'},model('block/b'):{'parent':'nekomc:block/a'}}),{'model_resolution'})
    def test_particle(self):self.assertEqual(self.codes({model('block/a'):mesh('nekomc:block/a',False),texture('block/a'):PNG}),{'missing_particle'})
    def test_generated(self):
        f={model('item/a'):{'parent':'builtin/generated','textures':{'layer0':'nekomc:item/a'}},texture('item/a'):PNG}
        self.assertEqual(self.codes(f),set());f[model('item/a')]['textures']={}
        self.assertEqual(self.codes(f),{'missing_layer'})
    def test_item_definition_missing(self):self.assertEqual(self.codes({item('a'):{'model':{'type':'minecraft:model','model':'nekomc:item/missing'}}}),{'model_resolution'})
    def test_nested_item(self):
        child={'type':'minecraft:model','model':'nekomc:item/a'}
        f={model('item/a'):mesh('nekomc:item/a'),texture('item/a'):PNG,item('a'):{'model':{'type':'minecraft:condition','on_true':child,'on_false':{'type':'minecraft:empty'}}}}
        self.assertEqual(self.codes(f),set())
    def test_unknown_definition(self):self.assertEqual(self.codes({item('a'):{'model':{'type':'minecraft:unknown'}}}),{'item_definition'})
    def test_override(self):
        with self.assertRaisesRegex(ValueError,'override'):audit({'assets/minecraft/atlases/blocks.json':{'sources':[]}})
    def test_unknown_atlas(self):
        with self.assertRaisesRegex(ValueError,'unsupported official'):audit({}, {'assets/minecraft/atlases/blocks.json':{'sources':[{'type':'minecraft:filter'}]}})
    def test_block_atlas_only(self):self.assertEqual(self.codes({model('block/a'):mesh('nekomc:item/a'),texture('item/a'):PNG}),{'outside_atlas'})
    def test_bad_png_signature(self):self.assertEqual(self.codes({model('block/a'):mesh('nekomc:block/a'),texture('block/a'):b'not PNG'}),{'missing_png'})
if __name__=='__main__':unittest.main()
