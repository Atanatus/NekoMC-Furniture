#!/usr/bin/env python3
"""Exercise the actual CLI against a disposable server-shaped directory.
Inputs are two valid packs (original or locally built). No Paper or client starts.
"""
from pathlib import Path
import argparse, hashlib, json, shutil, socket, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import PackDelivery as P
def freeport():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def main():
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument('--baseline',required=True,type=Path);arg.add_argument('--candidate',required=True,type=Path);arg.add_argument('--qa',type=Path);a=arg.parse_args()
    baseinfo=P.pack_qa(a.baseline);newinfo=P.pack_qa(a.candidate)
    assert baseinfo['sha256']!=newinfo['sha256']
    with tempfile.TemporaryDirectory(prefix='nekomc-delivery-probe-') as tmp:
        root=Path(tmp);srv=root/'server';srv.mkdir();(srv/'pack').mkdir();(srv/'world').mkdir()
        marker=srv/'world'/'level.dat';marker.write_bytes(b'isolated fixture; never a real world')
        mark=P.digest(marker)
        pack=srv/'pack'/'nekomc-clean.zip';shutil.copyfile(a.baseline,pack)
        httpport=freeport();paperport=freeport()
        while paperport==httpport:paperport=freeport()
        prop=srv/'server.properties'
        original=(f'# fixture\r\nserver-ip=127.0.0.1\r\nserver-port={paperport}\r\nresource-pack=http\\://127.0.0.1\\:{httpport}/nekomc-clean.zip\r\nresource-pack-sha1={baseinfo["sha1"]}\r\nrequire-resource-pack=true\r\nmotd=keep exact\r\nlevel-name=world\r\n').encode()
        prop.write_bytes(original);st=root/'plan'
        script=Path(__file__).with_name('PackDelivery.py')
        results=[]
        def run(args,expect=0):
            r=subprocess.run([sys.executable,'-B',str(script),*args],capture_output=True,text=True,check=False)
            assert r.returncode==expect,(args,r.returncode,r.stdout,r.stderr)
            q=json.loads(r.stdout);results.append(q['status']);return q
        serverarg=['--server',str(srv)]
        run(['audit',*serverarg])
        run(['stage',*serverarg,'--candidate',str(a.candidate.resolve()),'--stage',str(st),'--sha256',newinfo['sha256']])
        assert P.digest(pack)==baseinfo['sha256'] and prop.read_bytes()==original
        run(['apply',*serverarg,'--stage',str(st)],expect=2)
        q=run(['apply',*serverarg,'--stage',str(st),'--server-stopped']);assert q['pack_sha1']==newinfo['sha1']
        run(['audit',*serverarg]);assert P.digest(pack)==newinfo['sha256']
        assert prop.read_bytes()==P.update_properties(original,newinfo['sha1'])
        q=run(['rollback',*serverarg,'--stage',str(st),'--server-stopped'])
        assert q['status']=='RESTORED' and P.digest(pack)==baseinfo['sha256'] and prop.read_bytes()==original
        run(['apply',*serverarg,'--stage',str(st),'--server-stopped'])
        class Handler(BaseHTTPRequestHandler):
            def do_GET(handler):
                handler.send_response(200);handler.send_header('Content-Length',str(pack.stat().st_size));handler.end_headers()
                with pack.open('rb') as f:shutil.copyfileobj(f,handler.wfile)
            def log_message(self,*args):pass
        class Server(ThreadingHTTPServer):allow_reuse_address=True
        with Server(('127.0.0.1',httpport),Handler) as server:
            # This is solely a temporary loopback HTTP fixture.
            t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
            try:
                q=run(['probe-http',*serverarg]);assert q['sha1']==newinfo['sha1'] and q['bytes']==newinfo['size']
            finally:server.shutdown();t.join()
        assert P.digest(marker)==mark
        q={'status':'PASS','baseline':baseinfo,'candidate':newinfo,'cli_results':results,'world_changes':0,'paper_started':False,'probe_local_only':True}
        if a.qa:
            with a.qa.open('x',encoding='utf-8') as f:json.dump(q,f,indent=2)
        print(json.dumps(q))
if __name__=='__main__':main()

