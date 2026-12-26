"""Read-only resource-pack atlas checker for Minecraft 26.4; stdlib only."""
from pathlib import Path
import argparse,collections,functools,hashlib,json,re,sys,zipfile
ID=re.compile(r'[a-z0-9_.-]+:[a-z0-9_./-]+\Z')
def rid(s):
    if not isinstance(s,str): raise ValueError('invalid resource ID')
    s=s if ':' in s else 'minecraft:'+s
    if not ID.fullmatch(s) or any(t in ('','.','..') for t in s.split(':')[1].split('/')): raise ValueError('invalid resource ID')
    return s
def path(kind,i,ext='.json'):
    ns,p=rid(i).split(':');return f'assets/{ns}/{kind}/{p}{ext}'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
class Resources:
    def __init__(self,pack,vanilla):
        self.p,self.v=pack,vanilla;self.pnames=set(pack.namelist());self.vnames=set(vanilla.namelist())
        if len(self.pnames)!=len(pack.namelist()) or len(self.vnames)!=len(vanilla.namelist()):raise ValueError('duplicate ZIP entries')
    def bytes(self,n):
        z=self.p if n in self.pnames else self.v
        if n not in self.pnames and n not in self.vnames:raise ValueError('missing resource '+n)
        if z.getinfo(n).file_size>8*1024*1024:raise ValueError('resource too large '+n)
        return z.read(n)
    def json(self,n):return json.loads(self.bytes(n))
    @functools.lru_cache(maxsize=16384)
    def png(self,i):
        try:return self.bytes(path('textures',i,'.png')).startswith(b'\x89PNG\r\n\x1a\n')
        except ValueError:return False
class Atlas:
    def __init__(self,r):
        self.r=r;self.rules={};self.palettes={}
        if any('/atlases/' in n and n.endswith('.json') for n in r.pnames):raise ValueError('pack atlas override unsupported; review explicitly')
        for atlas in ('blocks','items'):
            rules=[];pal={}
            for s in r.json(f'assets/minecraft/atlases/{atlas}.json')['sources']:
                t=rid(s['type'])
                if t=='minecraft:directory':rules.append(('directory',s['source']+'/',s['prefix']))
                elif t=='minecraft:single':rules.append(('single',rid(s.get('sprite',s['resource'])),rid(s['resource'])))
                elif t=='minecraft:paletted_permutations':
                    for tx in s['textures']:
                        for suffix,perm in s['permutations'].items():pal[rid(tx)+'_'+suffix]=(rid(tx),rid(s['palette_key']),rid(perm))
                else:raise ValueError('unsupported official atlas source '+t)
            self.rules[atlas]=rules;self.palettes[atlas]=pal
    def source(self,atlas,i):
        ns,p=rid(i).split(':')
        for t,a,b in self.rules[atlas]:
            if t=='directory' and p.startswith(b):return (ns+':'+a+p[len(b):],)
            if t=='single' and i==a:return (b,)
        return self.palettes[atlas].get(i)
class Audit:
    def __init__(self,r):
        self.r=r;self.atlas=Atlas(r);self.cache={};self.errors=set();self.checked=set();self.definitions=0
    def error(self,model,code,detail):self.errors.add((model,code,str(detail)))
    def inherited(self,i,stack=()):
        i=rid(i)
        if i in stack:raise ValueError('parent cycle '+i)
        if len(stack)>64:raise ValueError('parent chain limit')
        if i in self.cache:return self.cache[i]
        if i=='minecraft:builtin/generated':return {},None,True
        obj=self.r.json(path('models',i))
        if not isinstance(obj,dict):raise ValueError('model object required')
        textures,elements,generated=self.inherited(obj['parent'],stack+(i,)) if 'parent' in obj else ({},None,False)
        textures=dict(textures);textures.update(obj.get('textures',{}))
        elements=obj.get('elements',elements)
        out=textures,elements,generated;self.cache[i]=out;return out
    def texture(self,model,value,tex,atlases,chain=()):
        if isinstance(value,dict):
            if not set(value)<= {'sprite','force_translucent','atlas'} or 'sprite' not in value:raise ValueError('unsupported texture object')
            if 'atlas' in value:
                a=rid(value['atlas']).split(':')[1]
                if a not in atlases:raise ValueError('unsupported explicit atlas')
                atlases=(a,)
            value=value['sprite']
        if not isinstance(value,str):raise ValueError('texture must be string or sprite object')
        if value.startswith('#'):
            k=value[1:]
            if k in chain or len(chain)>64:raise ValueError('alias cycle '+k)
            if k not in tex:raise ValueError('missing texture alias '+k)
            return self.texture(model,tex[k],tex,atlases,chain+(k,))
        i=rid(value); sources=[self.atlas.source(a,i) for a in atlases];sources=[s for s in sources if s]
        if not sources:self.error(model,'outside_atlas',i)
        elif not any(all(self.r.png(t) for t in s) for s in sources):self.error(model,'missing_png',i)
    def model(self,i,as_item=False):
        i=rid(i); key=(i,as_item)
        if key in self.checked:return
        self.checked.add(key)
        try:
            t,e,g=self.inherited(i)
            # Item definitions may display block-atlas sprites and item-atlas sprites.
            # Block-directory and mesh models use the block atlas by default.
            atlases=('blocks','items') if as_item or g or i.split(':')[1].startswith('item/') else ('blocks',)
            refs=[]
            if e:
                if 'particle' not in t:self.error(i,'missing_particle','particle')
                for el in e:
                    for face in el.get('faces',{}).values():refs.append(face['texture'])
            if g:
                layers=[k for k in t if re.fullmatch(r'layer[0-9]+',k)]
                if 'layer0' not in layers:self.error(i,'missing_layer','layer0')
            # Check every effective binding, including particle and unused aliases.
            refs.extend('#'+k for k in t)
            for ref in set(refs):
                try:self.texture(i,ref,t,atlases)
                except (ValueError,TypeError,KeyError) as ex:self.error(i,'texture_resolution',str(ex))
        except (ValueError,TypeError,KeyError,AttributeError) as ex:self.error(i,'model_resolution',str(ex))
    def item(self,obj,source,depth=0):
        if depth>64:raise ValueError('item definition nesting limit')
        if not isinstance(obj,dict):raise ValueError('item model object required')
        typ=rid(obj['type'])
        if typ=='minecraft:model':self.model(obj['model'],True)
        elif typ=='minecraft:empty':pass
        elif typ=='minecraft:composite':
            for m in obj['models']:self.item(m,source,depth+1)
        elif typ=='minecraft:condition':
            for k in ('on_true','on_false'):self.item(obj[k],source,depth+1)
        elif typ in ('minecraft:select','minecraft:range_dispatch'):
            for child in obj['cases' if typ.endswith('select') else 'entries']:self.item(child['model'],source,depth+1)
            if 'fallback' in obj:self.item(obj['fallback'],source,depth+1)
        else:raise ValueError('unsupported item model type '+typ)
    def run(self):
        for n in sorted(self.r.pnames):
            if n.startswith('assets/nekomc/models/') and n.endswith('.json'):
                self.model('nekomc:'+n[len('assets/nekomc/models/'):-5])
            elif n.startswith('assets/nekomc/items/') and n.endswith('.json'):
                self.definitions+=1
                try:self.item(self.r.json(n)['model'],n)
                except (ValueError,TypeError,KeyError,AttributeError) as ex:self.error(n,'item_definition',str(ex))
        return {'model_contexts':len(self.checked),'item_definitions':self.definitions,'error_count':len(self.errors),'errors':[dict(model=a,code=b,detail=c) for a,b,c in sorted(self.errors)]}
def verify(pack,client):
    with zipfile.ZipFile(pack) as p,zipfile.ZipFile(client) as v:return Audit(Resources(p,v)).run()
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--pack',required=True,type=Path);a.add_argument('--client',required=True,type=Path);x=a.parse_args()
    try:
        result=verify(x.pack,x.client);result['pack_sha256']=sha(x.pack);result['client_sha256']=sha(x.client)
        print(json.dumps(result,indent=2));return 1 if result['error_count'] else 0
    except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as e:
        print(json.dumps({'fatal':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
