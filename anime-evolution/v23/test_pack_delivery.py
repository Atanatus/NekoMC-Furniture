#!/usr/bin/env python3
"""Synthetic fixture tests. No real Minecraft server, world, or network endpoints."""
from pathlib import Path
import contextlib, hashlib, io, json, os, socket, tempfile, threading, unittest, zipfile
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import PackDelivery as P

def make_zip(path,variant='A',meta=None,extras=None):
    if meta is None:meta={'pack':{'min_format':104,'max_format':104,'description':'Fixture art'}}
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta',json.dumps(meta))
        z.writestr('assets/example/textures/item/example.png',variant.encode())
        for name,content in extras or []:z.writestr(name,content)

def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def allbytes(root):
    return {f.relative_to(root).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in root.rglob('*') if f.is_file()}

class Fixture(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.server=self.root/'server';self.server.mkdir();(self.server/'pack').mkdir();(self.server/'world').mkdir()
        (self.server/'world'/'level.dat').write_bytes(b'unchanged private world fixture')
        self.prop=self.server/'server.properties';self.pack=self.server/'pack'/'nekomc-clean.zip'
        make_zip(self.pack);self.candidate=self.root/'candidate.zip';make_zip(self.candidate,'B')
        self.gameport=port();self.webport=port()
        while self.webport==self.gameport:self.webport=port()
        self.original=(f'# preserved header\r\nserver-ip=127.0.0.1\r\nserver-port={self.gameport}\r\nresource-pack=http\\://127.0.0.1\\:{self.webport}/nekomc-clean.zip\r\nresource-pack-sha1={P.digest(self.pack,"sha1")}\r\nrequire-resource-pack=false\r\nresource-pack-id=fixture-uuid\r\nmotd=keep\\\r\n  continuation\r\nlevel-name=world\r\n').encode()
        self.prop.write_bytes(self.original)
        self.stage=self.root/'stage';self.world=allbytes(self.server/'world')
        self.oldpack=self.pack.read_bytes()
    def tearDown(self):
        self.assertEqual(self.world,allbytes(self.server/'world'));self.temp.cleanup()
    def plan(self):
        return P.stage(self.server,'pack/nekomc-clean.zip',self.candidate,self.stage,P.digest(self.candidate))
    def install(self):
        self.plan();return P.apply_plan(self.stage,self.server,True)
    def test_audit_initial_not_required(self):
        q=P.audit(self.server,'pack/nekomc-clean.zip');self.assertEqual(q['status'],'FAIL');self.assertTrue(q['hash_matches']);self.assertEqual(q['scope'],'loopback')
    def test_stage_no_mutation(self):
        old=allbytes(self.server);self.assertEqual(self.plan()['status'],'READY');self.assertEqual(old,allbytes(self.server));self.assertTrue((self.stage/'plan.json').is_file())
    def test_install_and_recheck(self):
        q=self.install();self.assertEqual(q['status'],'INSTALLED');self.assertEqual(self.pack.read_bytes(),self.candidate.read_bytes());self.assertEqual(P.audit(self.server,'pack/nekomc-clean.zip')['status'],'PASS')
        self.assertFalse((self.server/'.nekomc-pack-delivery.lock').exists())
        self.assertEqual(self.prop.read_bytes(),P.update_properties(self.original,P.digest(self.candidate,'sha1')))
    def test_preserve_other_properties(self):
        self.install()
        actual=self.prop.read_bytes().split(b'\r\n');old=self.original.split(b'\r\n')
        self.assertEqual([x for x in actual if not x.startswith((b'resource-pack-sha1=',b'require-resource-pack='))],[x for x in old if not x.startswith((b'resource-pack-sha1=',b'require-resource-pack='))])
    def test_explicit_gate(self):
        self.plan()
        with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server)
        self.assertEqual(self.pack.read_bytes(),self.oldpack)
    def test_duplicate_property(self):
        self.prop.write_bytes(self.original+b'  resource-pack-sha1 : '+b'0'*40+b'\r\n')
        with self.assertRaises(P.DeliveryError):self.plan()
    def test_escaped_duplicate(self):
        self.prop.write_bytes(self.original+b'resource\\u002dpack-sha1='+b'0'*40+b'\r\n')
        with self.assertRaises(P.DeliveryError):self.plan()
    def test_continuation_duplicate(self):
        self.prop.write_bytes(self.original+b'resource-pack-\\\r\n sha1='+b'0'*40+b'\r\n')
        with self.assertRaises(P.DeliveryError):self.plan()
    def test_candidate_bad_hash(self):
        with self.assertRaises(P.DeliveryError):P.stage(self.server,'pack/nekomc-clean.zip',self.candidate,self.stage,'0'*64)
        self.assertFalse(self.stage.exists())
    def test_config_stale_hash(self):
        self.prop.write_bytes(self.original.replace(P.digest(self.pack,'sha1').encode(),b'0'*40))
        with self.assertRaises(P.DeliveryError):self.plan()
    def test_changed_properties_after_plan(self):
        self.plan();self.prop.write_bytes(self.original+b'new=value\r\n')
        with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server,True)
        self.assertEqual(self.pack.read_bytes(),self.oldpack)
    def test_changed_pack_after_plan(self):
        self.plan();make_zip(self.pack,'C')
        with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server,True)
    def test_plan_file_tamper(self):
        self.plan();(self.stage/'new.properties').write_bytes(b'bad')
        with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server,True)
    def test_wrong_server(self):
        self.plan();wrong=self.root/'wrong';wrong.mkdir()
        with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,wrong,True)
    def test_lock_conflict(self):
        self.plan();lock=self.server/'.nekomc-pack-delivery.lock';lock.write_bytes(b'other runner')
        with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server,True)
        self.assertEqual(lock.read_bytes(),b'other runner')
    def test_active_paper_port(self):
        self.plan()
        with socket.socket() as s:
            s.bind(('127.0.0.1',self.gameport));s.listen(1)
            with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server,True)
        self.assertEqual(self.pack.read_bytes(),self.oldpack)
    def test_active_http_port(self):
        self.plan()
        with socket.socket() as s:
            s.bind(('127.0.0.1',self.webport));s.listen(1)
            with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server,True)
        self.assertEqual(self.pack.read_bytes(),self.oldpack)
    def test_idempotent(self):
        self.install();before=allbytes(self.server);q=P.apply_plan(self.stage,self.server,True)
        self.assertEqual(q['status'],'ALREADY_APPLIED');self.assertEqual(before,allbytes(self.server))
    def test_rollback(self):
        self.install();self.assertEqual(P.rollback(self.stage,self.server,True)['status'],'RESTORED')
        self.assertEqual(self.prop.read_bytes(),self.original);self.assertEqual(self.pack.read_bytes(),self.oldpack)
    def test_rollback_partial(self):
        self.plan();self.pack.write_bytes(self.candidate.read_bytes())
        with self.assertRaises(P.DeliveryError):P.apply_plan(self.stage,self.server,True)
        self.assertEqual(P.rollback(self.stage,self.server,True)['status'],'RESTORED')
        self.assertEqual(self.pack.read_bytes(),self.oldpack)
    def test_rollback_refuses_externally_changed(self):
        self.install();self.prop.write_bytes(self.prop.read_bytes()+b'changed=yes\r\n')
        with self.assertRaises(P.DeliveryError):P.rollback(self.stage,self.server,True)
        self.assertEqual(self.pack.read_bytes(),self.candidate.read_bytes())
    def test_failure_after_pack_copy_rolls_back(self):
        self.plan();orig=P.atomic_copy;count=[0]
        def fail_second(src,dest,*args):
            count[0]+=1
            if count[0]==2:raise OSError('synthetic write failure')
            orig(src,dest,*args)
        P.atomic_copy=fail_second
        try:
            with self.assertRaises(OSError):P.apply_plan(self.stage,self.server,True)
        finally:P.atomic_copy=orig
        self.assertEqual(self.pack.read_bytes(),self.oldpack);self.assertEqual(self.prop.read_bytes(),self.original)
    def test_atomic_copy_candidate_tamper(self):
        before=self.pack.read_bytes()
        with self.assertRaises(P.DeliveryError):P.atomic_copy(self.candidate,self.pack,'0'*64,P.digest(self.pack))
        self.assertEqual(self.pack.read_bytes(),before)
    def test_atomic_copy_target_stale(self):
        before=self.pack.read_bytes()
        with self.assertRaises(P.DeliveryError):P.atomic_copy(self.candidate,self.pack,P.digest(self.candidate),'0'*64)
        self.assertEqual(self.pack.read_bytes(),before)
    def test_unsafe_stage_in_server(self):
        with self.assertRaises(P.DeliveryError):P.stage(self.server,'pack/nekomc-clean.zip',self.candidate,self.server/'stage',P.digest(self.candidate))
    def test_unsafe_world_pack_path(self):
        make_zip(self.server/'world'/'test.zip')
        self.world=allbytes(self.server/'world')
        with self.assertRaises(P.DeliveryError):P.server_files(self.server,'world/test.zip')
    def test_pack_symlink(self):
        target=self.root/'outside.zip';target.write_bytes(self.oldpack);self.pack.unlink()
        try:self.pack.symlink_to(target)
        except OSError as e:
            if os.name=='nt' and getattr(e,'winerror',None)==1314:self.skipTest('Windows symlink privilege unavailable')
            raise
        with self.assertRaises(P.DeliveryError):P.server_files(self.server,'pack/nekomc-clean.zip')
    def test_candidate_symlink(self):
        link=self.root/'link.zip'
        try:link.symlink_to(self.candidate)
        except OSError as e:
            if os.name=='nt' and getattr(e,'winerror',None)==1314:self.skipTest('Windows symlink privilege unavailable')
            raise
        with self.assertRaises(P.DeliveryError):P.stage(self.server,'pack/nekomc-clean.zip',link,self.stage,P.digest(self.candidate))
    def test_bad_url_filename(self):
        self.prop.write_bytes(self.original.replace(b'nekomc-clean.zip',b'wrong.zip'))
        with self.assertRaises(P.DeliveryError):self.plan()
    def test_bad_url_credentials(self):
        self.prop.write_bytes(self.original.replace(b'127.0.0.1\\:',b'abc@127.0.0.1\\:'))
        with self.assertRaises(P.DeliveryError):self.plan()
    def test_http_actual_bytes(self):
        self.install();payload=self.pack.read_bytes()
        with self.serve(payload) as server:
            q=P.probe_http(self.server,'pack/nekomc-clean.zip')
        self.assertEqual(q['status'],'PASS');self.assertFalse(q['external_delivery_verified'])
    def test_http_wrong_same_size(self):
        self.install();payload=bytearray(self.pack.read_bytes());payload[0]^=1
        with self.serve(bytes(payload)):
            with self.assertRaises(P.DeliveryError):P.probe_http(self.server,'pack/nekomc-clean.zip')
    def test_http_wrong_length(self):
        self.install()
        with self.serve(b'wrong'):
            with self.assertRaises(P.DeliveryError):P.probe_http(self.server,'pack/nekomc-clean.zip')
    def test_http_redirect_rejected(self):
        self.install()
        with self.serve(b'',status=302):
            with self.assertRaises(Exception):P.probe_http(self.server,'pack/nekomc-clean.zip')
    @contextlib.contextmanager
    def serve(self,payload,status=200):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(handler):
                handler.send_response(status)
                if status==302:handler.send_header('Location','http://127.0.0.1/redirect')
                handler.send_header('Content-Length',str(len(payload)));handler.end_headers()
                if status==200:handler.wfile.write(payload)
            def log_message(self,*args):pass
        class Server(ThreadingHTTPServer):allow_reuse_address=True
        with Server(('127.0.0.1',self.webport),Handler) as server:
            t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
            try:yield server
            finally:server.shutdown();t.join()

class Unit(unittest.TestCase):
    def test_url_scopes(self):
        for u,scope in [
            ('http://localhost/pack.zip','loopback'),('http://127.99.0.1/pack.zip','loopback'),('http://[::1]/pack.zip','loopback'),('http://192.168.10.1/pack.zip','private_or_local'),('https://pack.example.com/pack.zip','external_unverified')]:
            with self.subTest(u=u):self.assertEqual(P.url_info(u,'pack.zip')[1],scope)
    def test_url_invalid(self):
        for u in ['file:///pack.zip','http://user:pass@x/pack.zip','https://x/pack.zip#fragment','http://x:99999/pack.zip','http://x/wrong.zip','http://x/p ack.zip','http://x/pack%00.zip','']:
            with self.subTest(u=u),self.assertRaises(P.DeliveryError):P.url_info(u,'pack.zip')
    def test_pack_formats(self):
        cases=[
            ({'pack':{'description':'x','min_format':104,'max_format':104}},True),
            ({'pack':{'description':'x','min_format':[104,0],'max_format':[104,2]}},True),
            ({'pack':{'description':'x','pack_format':104}},False),
            ({'pack':{'description':'x','pack_format':100,'supported_formats':{'min_inclusive':100,'max_inclusive':104}}},False),
            ({'pack':{'description':'x','pack_format':99}},False),
            ({'pack':{'description':'x','min_format':105,'max_format':106}},False),
            ({'pack':{'description':'x','min_format':True,'max_format':104}},False),
            ({'pack':{'description':'x','min_format':104,'max_format':104,'supported_formats':[104,104]}},False),
            ({'pack':{'description':'x','min_format':64,'max_format':104}},False),
            ({'bad':{}},False)]
        with tempfile.TemporaryDirectory() as t:
            for i,(meta,ok) in enumerate(cases):
                f=Path(t)/f'{i}.zip';make_zip(f,meta=meta)
                with self.subTest(i=i):
                    if ok:self.assertEqual(P.pack_qa(f)['format'],104)
                    else:
                        with self.assertRaises(P.DeliveryError):P.pack_qa(f)
    def test_zip_path_reject(self):
        with tempfile.TemporaryDirectory() as t:
            for i,name in enumerate(['../evil','/evil','assets/../evil','assets//evil','assets/./evil','C:/evil','ASSETS/example/textures/item/example.png']):
                f=Path(t)/f'{i}.zip';make_zip(f,extras=[(name,b'bad')])
                with self.subTest(name=name),self.assertRaises(P.DeliveryError):P.pack_qa(f)
    def test_raw_zip_names_rejected(self):
        for bad in (b'assets\\evil',b'assets\x00evil',b'assets\x7fevil'):
            with self.subTest(bad=bad),tempfile.TemporaryDirectory() as d:
                f=Path(d)/'raw.zip';make_zip(f,extras=[('assets/evil',b'bad')])
                raw=f.read_bytes();assert raw.count(b'assets/evil')==2 and len(bad)==len(b'assets/evil')
                f.write_bytes(raw.replace(b'assets/evil',bad))
                with zipfile.ZipFile(f) as z:self.assertEqual(z.infolist()[-1].orig_filename.encode(),bad)
                with self.assertRaises(P.DeliveryError):P.pack_qa(f)
    def test_bad_zip_and_structures(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'bad.zip';f.write_bytes(b'not zip')
            with self.assertRaises(P.DeliveryError):P.pack_qa(f)
            with zipfile.ZipFile(f,'w') as z:z.writestr('nested/pack.mcmeta','{}')
            with self.assertRaises(P.DeliveryError):P.pack_qa(f)
            with zipfile.ZipFile(f,'w') as z:z.writestr('pack.mcmeta','{bad}')
            with self.assertRaises(P.DeliveryError):P.pack_qa(f)
            with zipfile.ZipFile(f,'w') as z:z.writestr('pack.mcmeta',json.dumps({'pack':{'description':'x','min_format':104,'max_format':104}}))
            with self.assertRaises(P.DeliveryError):P.pack_qa(f)
    def test_missing_fields_append(self):
        for data in (b'resource-pack=http\\://host/x.zip',b'resource-pack=http\\://host/x.zip\n',b'# test\r\nresource-pack=http\\://host/x.zip\r\n'):
            with self.subTest(data=data):
                out=P.update_properties(data,'a'*40);_,p=P.property_lines(out)
                self.assertEqual(p['resource-pack-sha1'][0],'a'*40);self.assertEqual(p['require-resource-pack'][0],'true')
    def test_multiline_hash_denied(self):
        with self.assertRaises(P.DeliveryError):P.update_properties(b'resource-pack-sha1=abc\\\n def\n','a'*40)
    def test_opaque_noncritical_preserved(self):
        s=b'foo=abc\x85def\r\n! comment\r\nresource-pack-sha1=' + b'a'*40 + b'\r\nrequire-resource-pack=false\r\n'
        r=P.update_properties(s,'b'*40);self.assertIn(b'foo=abc\x85def\r\n! comment\r\n',r)
    def test_many_property_variants(self):
        for newline in (b'\n',b'\r\n',b'\r'):
            for key in (b'resource-pack-sha1',b'resource\\u002dpack-sha1'):
                for sep in (b'=',b':',b' ',b' = '):
                    src=b'# keep'+newline+key+sep+b'a'*40+newline+b'require-resource-pack=false'+newline
                    out=P.update_properties(src,'b'*40);_,p=P.property_lines(out)
                    self.assertEqual(p['resource-pack-sha1'][0],'b'*40)
                    self.assertEqual(p['require-resource-pack'][0],'true')

if __name__=='__main__':unittest.main(verbosity=2)

