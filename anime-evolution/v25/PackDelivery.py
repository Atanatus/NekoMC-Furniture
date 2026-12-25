#!/usr/bin/env python3
"""NekoMC PackDelivery v23. Opt-in server-side resource-pack staging and update.
No processes are launched or stopped. No client or world writes.
"""
from pathlib import Path
from contextlib import contextmanager, ExitStack
import argparse, hashlib, io, ipaddress, json, os, re, shutil, socket, stat, tempfile
import urllib.parse, urllib.request, zipfile, time

MAX_ZIP=256*1024*1024
MAX_RAW=1024*1024*1024
MAX_ENTRIES=50000
CRITICAL={'resource-pack','resource-pack-sha1','require-resource-pack','server-ip','server-port'}
HEX40=re.compile(r'[0-9a-f]{40}')
HEX64=re.compile(r'[0-9a-f]{64}')

class DeliveryError(ValueError): pass
def need(test,msg):
    if not test: raise DeliveryError(msg)
def digest(path,alg='sha256'):
    h=hashlib.new(alg)
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def hashbytes(data):return hashlib.sha256(data).hexdigest()

def java_unescape(value):
    out=[]; i=0
    while i<len(value):
        ch=value[i];i+=1
        if ch!='\\':out.append(ch);continue
        need(i<len(value),'Invalid property escape')
        ch=value[i];i+=1
        if ch=='u':
            sub=value[i:i+4];need(len(sub)==4 and re.fullmatch('[0-9a-fA-F]{4}',sub),'Invalid Unicode escape')
            out.append(chr(int(sub,16)));i+=4
        else:out.append({'t':'\t','n':'\n','r':'\r','f':'\f'}.get(ch,ch))
    return ''.join(out)

def property_lines(data):
    """Parse Java Properties logical lines without rewriting unrelated bytes."""
    need(b'\x00' not in data and len(data)<=2*1024*1024,'Invalid properties file')
    lines=re.findall(r'[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+$',data.decode('latin-1'))
    parsed={}; i=0
    while i<len(lines):
        start=i; s=lines[i].rstrip('\r\n');i+=1
        if not s.lstrip(' \t\f') or s.lstrip(' \t\f').startswith(('#','!')):continue
        while (len(s)-len(s.rstrip('\\')))%2:
            need(i<len(lines),'Unterminated property continuation')
            s=s[:-1]+lines[i].rstrip('\r\n').lstrip(' \t\f');i+=1
        s=s.lstrip(' \t\f');j=0;esc=False
        while j<len(s):
            ch=s[j]
            if not esc and ch in '=:\t\f ':break
            if ch=='\\' and not esc:esc=True
            else:esc=False
            j+=1
        key=java_unescape(s[:j])
        v=s[j:].lstrip(' \t\f')
        if v.startswith((':','=')):v=v[1:].lstrip(' \t\f')
        if key in CRITICAL:
            need(key not in parsed,'Duplicate delivery/network property: '+key)
            parsed[key]=(java_unescape(v),start,i)
    return lines,parsed

def update_properties(data,sha1):
    need(bool(HEX40.fullmatch(sha1)),'Invalid SHA1')
    lines,props=property_lines(data)
    sep='\r\n' if b'\r\n' in data else '\n'
    edits=[]
    for key,val in [('resource-pack-sha1',sha1),('require-resource-pack','true')]:
        if key in props:
            _,a,b=props[key];need(b==a+1,'Refusing multiline delivery setting')
            end='\r\n' if lines[a].endswith('\r\n') else '\n' if lines[a].endswith('\n') else '\r' if lines[a].endswith('\r') else ''
            edits.append((a,b,key+'='+val+end))
        else:
            edits.append((len(lines),len(lines),key+'='+val+sep))
    for a,b,v in sorted(edits,key=lambda item:item[0],reverse=True):
        if a==len(lines) and a and not lines[-1].endswith(('\n','\r')):lines[-1]+=sep
        lines[a:b]=[v]
    out=''.join(lines).encode('latin-1')
    _,after=property_lines(out)
    need(after['resource-pack-sha1'][0]==sha1 and after['require-resource-pack'][0]=='true','Unable to update delivery fields')
    for key in ('resource-pack','server-ip','server-port'):
        need((props.get(key) or ('',))[0]==(after.get(key) or ('',))[0],'Unexpected config change')
    return out

def props_value(props,key,default=''):
    return props.get(key,(default,))[0]
def url_info(value,packname):
    need(bool(value) and not any(ord(ch)<33 or ord(ch)==127 for ch in value),'Missing or invalid resource-pack URL')
    try:u=urllib.parse.urlsplit(value);port=u.port
    except ValueError as e:raise DeliveryError('Invalid resource-pack URL') from e
    need(u.scheme in ('http','https') and u.hostname and not u.username and not u.password and not u.fragment,'Require HTTP(S) URL without credentials or fragment')
    name=urllib.parse.unquote(u.path.rsplit('/',1)[-1])
    need(name==packname,'URL file name does not match server pack file')
    h=u.hostname.lower().rstrip('.')
    try:addr=ipaddress.ip_address(h)
    except ValueError:addr=None
    scope='loopback' if h=='localhost' or h.endswith('.localhost') or (addr and addr.is_loopback) else 'private_or_local' if h.endswith('.local') or (addr and not addr.is_global) else 'external_unverified'
    return u,scope,port or (443 if u.scheme=='https' else 80)

def fmt(value,upper=False):
    if type(value) is int and value>=0:return (value,2147483647 if upper else 0)
    if type(value) is list and len(value) in (1,2) and all(type(x) is int and x>=0 for x in value):
        return tuple(value+[2147483647 if upper else 0]*(2-len(value)))
    raise DeliveryError('Invalid pack format value')
def pack_qa(path,required_format=104):
    need(path.is_file() and not path.is_symlink(),'Pack must be regular ZIP')
    need(0<path.stat().st_size<=MAX_ZIP,'Pack exceeds supported size')
    seen=set();total=0
    try:
        with zipfile.ZipFile(path) as z:
            infos=z.infolist();need(1<=len(infos)<=MAX_ENTRIES,'Invalid ZIP entry count')
            for item in infos:
                n=item.orig_filename
                need(n==item.filename,'ZIP name was normalized or truncated')
                need(n and '\\' not in n and not n.startswith('/') and ':' not in n and not any(ord(c)<32 or ord(c)==127 for c in n),'Unsafe ZIP path')
                parts=n.rstrip('/').split('/')
                need(all(x not in ('','.','..') for x in parts),'Unsafe ZIP path')
                collision=n.rstrip('/').casefold()
                need(collision not in seen,'Duplicate/case-colliding ZIP path');seen.add(collision)
                mode=(item.external_attr>>16)&0o170000
                need(mode in (0,stat.S_IFREG,stat.S_IFDIR) and not item.flag_bits&1,'Special/encrypted entry denied')
                need(item.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),'ZIP compression unsupported by Java')
                total+=item.file_size;need(total<=MAX_RAW,'Expanded ZIP too large')
            need('pack.mcmeta' in z.namelist(),'Pack lacks root pack.mcmeta')
            need(z.getinfo('pack.mcmeta').file_size<=65536,'Oversized pack metadata')
            meta=json.loads(z.read('pack.mcmeta'))
            need(type(meta) is dict and type(meta.get('pack')) is dict,'Invalid pack metadata')
            p=meta['pack'];need('description' in p,'Pack description missing')
            if 'min_format' in p and 'max_format' in p:
                lo,hi=fmt(p['min_format']),fmt(p['max_format'],True)
                if lo[0]>=65:need('supported_formats' not in p,'Legacy supported_formats not allowed for modern pack')
                else:need('pack_format' in p and 'supported_formats' in p,'Legacy-compatible range needs legacy fields')
            elif 'pack_format' in p and required_format<65:
                lo=hi=fmt(p['pack_format'])
                if 'supported_formats' in p:
                    s=p['supported_formats']
                    if isinstance(s,dict):lo,hi=fmt(s['min_inclusive']),fmt(s['max_inclusive'])
                    elif isinstance(s,list) and len(s)==2:lo,hi=fmt(s[0]),fmt(s[1])
                    else:lo=hi=fmt(s)
            else:raise DeliveryError('Pack format range missing; 26.4 requires min_format/max_format')
            need(lo<=fmt(required_format)<=hi,'Pack format incompatible')
            need(any(n.startswith('assets/') and not n.endswith('/') for n in z.namelist()),'Pack lacks assets')
            need(z.testzip() is None,'Corrupt ZIP entry')
    except (zipfile.BadZipFile,RuntimeError,KeyError,UnicodeError,json.JSONDecodeError,NotImplementedError,TypeError) as e:
        raise DeliveryError('Malformed resource pack') from e
    return {'size':path.stat().st_size,'sha256':digest(path),'sha1':digest(path,'sha1'),'entries':len(infos),'raw_bytes':total,'format':required_format}

def server_files(server,pack_rel):
    server=Path(server).resolve(strict=True)
    need(server.is_dir(),'Server directory missing')
    rel=Path(pack_rel)
    need(not rel.is_absolute() and rel.parts and rel.parts[0].lower() in ('pack','resourcepacks','resource-packs') and all(x not in ('..','.') for x in rel.parts) and rel.suffix.lower()=='.zip','Pack path must be relative ZIP inside server')
    props=server/'server.properties';rawpack=server/rel
    need(props.is_file() and not props.is_symlink(),'Missing/unsafe server.properties')
    cur=rawpack
    while cur!=server:
        need(not cur.is_symlink(),'Symlink in server pack path');cur=cur.parent
    pack=rawpack.resolve(strict=True)
    need(pack.is_file() and pack.is_relative_to(server),'Pack must be an existing file in server directory')
    return server,props,pack

def state_of(server,pack_rel,required_format=104):
    server,prop,pack=server_files(server,pack_rel)
    data=prop.read_bytes();_,parsed=property_lines(data)
    packinfo=pack_qa(pack,required_format)
    u,scope,httpport=url_info(props_value(parsed,'resource-pack'),pack.name)
    sh=props_value(parsed,'resource-pack-sha1').lower()
    need(bool(HEX40.fullmatch(sh)),'Configured resource-pack-sha1 missing or malformed')
    forced=props_value(parsed,'require-resource-pack','false').lower()
    need(forced in ('true','false'),'Invalid require-resource-pack value')
    portstr=props_value(parsed,'server-port','25565')
    need(portstr.isascii() and portstr.isdigit() and 1<=int(portstr)<=65535,'Invalid Paper port')
    bind=props_value(parsed,'server-ip','').strip()
    if bind:
        try:ipaddress.ip_address(bind)
        except ValueError as e:raise DeliveryError('Paper bind address must be an IP or empty') from e
    return {'server':server,'prop':prop,'pack':pack,'data':data,'parsed':parsed,'info':packinfo,'url':u,'scope':scope,'httpport':httpport,'port':int(portstr),'bind':bind,'matches':sh==packinfo['sha1'],'required':forced=='true'}

def audit(server,pack_rel,required_format=104):
    s=state_of(server,pack_rel,required_format);return {'status':'PASS' if s['matches'] and s['required'] else 'FAIL','hash_matches':s['matches'],'required':s['required'],'scope':s['scope'],'external_delivery_verified':False,'warning':'URL loopback only; remote players cannot download this pack' if s['scope']=='loopback' else 'External accessibility must be tested from a client','pack':s['info']}

def exclusive_copy(src,dest):
    with dest.open('xb') as f,src.open('rb') as old:
        shutil.copyfileobj(old,f,1024*1024);f.flush();os.fsync(f.fileno())
def write_exclusive(path,data):
    with path.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
def atomic_copy(src,target,expected_source,expected_target):
    # Same-directory temporary then replace even when stage lives on another drive.
    fd,tmp=tempfile.mkstemp(prefix='.nekomc-pack-',dir=target.parent)
    try:
        with os.fdopen(fd,'wb') as f,src.open('rb') as a:
            shutil.copyfileobj(a,f,1024*1024);f.flush();os.fsync(f.fileno())
        need(digest(Path(tmp))==expected_source,'Staged bytes changed before replacement')
        need(target.is_file() and not target.is_symlink() and digest(target)==expected_target,'Target changed before replacement')
        os.chmod(tmp,stat.S_IMODE(target.stat().st_mode));os.replace(tmp,target)
        if os.name!='nt':
            dfd=os.open(target.parent,os.O_RDONLY);
            try:os.fsync(dfd)
            finally:os.close(dfd)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def stage(server,pack_rel,candidate,dest,expected_sha256,required_format=104):
    need(bool(HEX64.fullmatch(expected_sha256)),'Expected candidate SHA256 required')
    s=state_of(server,pack_rel,required_format)
    need(s['matches'],'Installed pack hash does not match config; audit/recover first')
    candidate=Path(candidate);need(not candidate.is_symlink(),'Candidate must not be a symlink');candidate=candidate.resolve(strict=True);new=pack_qa(candidate,required_format)
    need(new['sha256']==expected_sha256,'Candidate SHA256 mismatch')
    dest=Path(dest).resolve();need(not dest.exists() and not dest.is_relative_to(s['server']),'Use a new staging directory outside server')
    dest.mkdir(mode=0o700,parents=False,exist_ok=False)
    exclusive_copy(s['pack'],dest/'old.pack.zip');exclusive_copy(candidate,dest/'new.pack.zip')
    write_exclusive(dest/'old.properties',s['data'])
    new_data=update_properties(s['data'],new['sha1']);write_exclusive(dest/'new.properties',new_data)
    m={'schema':1,'server':str(s['server']),'pack_rel':str(s['pack'].relative_to(s['server'])),'required_format':required_format,
       'old_pack':s['info']['sha256'],'new_pack':new['sha256'],'old_properties':hashbytes(s['data']),'new_properties':hashbytes(new_data)}
    need(digest(dest/'old.pack.zip')==m['old_pack'] and digest(dest/'new.pack.zip')==m['new_pack'],'Staging copy changed')
    need(digest(dest/'old.properties')==m['old_properties'] and digest(dest/'new.properties')==m['new_properties'],'Staging properties changed')
    write_exclusive(dest/'plan.json',json.dumps(m,indent=2).encode('utf-8'))
    return {'status':'READY','old_pack_sha256':m['old_pack'],'new_pack_sha256':m['new_pack'],'scope':s['scope'],'server_changes':0}

def read_plan(dest,expected_server):
    dest=Path(dest).resolve(strict=True)
    need(dest.is_dir() and (dest/'plan.json').is_file() and not (dest/'plan.json').is_symlink(),'Plan missing/unsafe')
    need((dest/'plan.json').stat().st_size<=16384,'Plan too large')
    m=json.loads((dest/'plan.json').read_text(encoding='utf-8'))
    need(type(m) is dict and m.get('schema')==1,'Unsupported plan')
    need(Path(m['server']).resolve(strict=True)==Path(expected_server).resolve(strict=True),'Plan belongs to another server')
    server,prop,pack=server_files(expected_server,m['pack_rel'])
    need(not dest.is_relative_to(server),'Staging directory must be outside server')
    for key,name in [('old_pack','old.pack.zip'),('new_pack','new.pack.zip'),('old_properties','old.properties'),('new_properties','new.properties')]:
        p=dest/name
        need(p.is_file() and not p.is_symlink() and type(m.get(key)) is str and bool(HEX64.fullmatch(m[key])) and digest(p)==m[key],'Plan file hash mismatch: '+name)
    old=pack_qa(dest/'old.pack.zip',m['required_format']);new=pack_qa(dest/'new.pack.zip',m['required_format'])
    oldprops=(dest/'old.properties').read_bytes();_,parsed=property_lines(oldprops)
    need(props_value(parsed,'resource-pack-sha1').lower()==old['sha1'],'Old backup mismatch')
    need(update_properties(oldprops,new['sha1'])==(dest/'new.properties').read_bytes(),'Plan changes unrelated properties')
    url_info(props_value(parsed,'resource-pack'),pack.name)
    return dest,m,server,prop,pack

@contextmanager
def stopped_guard(server,properties):
    _,p=property_lines(properties);ip=props_value(p,'server-ip','').strip()
    val=props_value(p,'server-port','25565');need(val.isascii() and val.isdigit() and 1<=int(val)<=65535,'Invalid Paper port')
    if ip:
        try:addr=ipaddress.ip_address(ip)
        except ValueError as e:raise DeliveryError('Invalid Paper bind address') from e
    else:addr=ipaddress.ip_address('0.0.0.0')
    # No socket reuse; binding while modifying blocks a normal server start.
    with ExitStack() as stack:
        def guard_port(address,port,label):
            sock=stack.enter_context(socket.socket(socket.AF_INET6 if address.version==6 else socket.AF_INET,socket.SOCK_STREAM))
            if os.name=='nt' and hasattr(socket,'SO_EXCLUSIVEADDRUSE'):sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            try:sock.bind((str(address),port))
            except OSError as e:raise DeliveryError(label+' port occupied; stop it manually') from e
        guard_port(addr,int(val),'Paper')
        u=urllib.parse.urlsplit(props_value(p,'resource-pack'));h=u.hostname or ''
        try:host_ip=ipaddress.ip_address(h)
        except ValueError:host_ip=None
        if host_ip and host_ip.is_loopback:
            guard_port(host_ip,u.port or (443 if u.scheme=='https' else 80),'Pack HTTP')
        elif h.lower()=='localhost':
            guard_port(ipaddress.ip_address('127.0.0.1'),u.port or (443 if u.scheme=='https' else 80),'Pack HTTP')
            if socket.has_ipv6:guard_port(ipaddress.ip_address('::1'),u.port or (443 if u.scheme=='https' else 80),'Pack HTTP IPv6')
        lock=server/'.nekomc-pack-delivery.lock'
        try:fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        except FileExistsError as e:raise DeliveryError('Delivery lock exists. Inspect previous run before manual recovery.') from e
        try:
            os.write(fd,b'PackDelivery v23\n');os.fsync(fd);yield
        finally:
            os.close(fd);lock.unlink()

def hashes(prop,pack):return digest(pack),digest(prop)
def known_pair(m,pair):
    return pair[0] in (m['old_pack'],m['new_pack']) and pair[1] in (m['old_properties'],m['new_properties'])
def restore(dest,m,prop,pack):
    cur=hashes(prop,pack);need(known_pair(m,cur),'Files changed externally; refusing rollback')
    if cur[0]!=m['old_pack']:atomic_copy(dest/'old.pack.zip',pack,m['old_pack'],cur[0])
    if cur[1]!=m['old_properties']:atomic_copy(dest/'old.properties',prop,m['old_properties'],cur[1])
    need(hashes(prop,pack)==(m['old_pack'],m['old_properties']),'Rollback verification failed')
def apply_plan(dest,server,confirm=False):
    need(confirm,'Explicit --server-stopped required; server is never stopped by this tool')
    dest,m,server,prop,pack=read_plan(dest,server)
    old=(m['old_pack'],m['old_properties']);new=(m['new_pack'],m['new_properties'])
    with stopped_guard(server,(dest/'old.properties').read_bytes()):
        cur=hashes(prop,pack)
        if cur==new:return {'status':'ALREADY_APPLIED','world_changes':0}
        need(cur==old,'Server files changed or update is partial; audit before applying')
        try:
            atomic_copy(dest/'new.pack.zip',pack,new[0],old[0])
            need(hashes(prop,pack)==(new[0],old[1]),'Pack replacement verification failed')
            atomic_copy(dest/'new.properties',prop,new[1],old[1])
            need(hashes(prop,pack)==new,'Property replacement verification failed')
            q=audit(server,m['pack_rel'],m['required_format']);need(q['status']=='PASS','Final delivery audit failed')
        except Exception:
            restore(dest,m,prop,pack);raise
    return {'status':'INSTALLED','world_changes':0,'pack_sha1':q['pack']['sha1'],'scope':q['scope'],'http_verified':False}

def rollback(dest,server,confirm=False):
    need(confirm,'Explicit --server-stopped required')
    dest,m,server,prop,pack=read_plan(dest,server)
    with stopped_guard(server,(dest/'old.properties').read_bytes()):restore(dest,m,prop,pack)
    return {'status':'RESTORED','world_changes':0}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def probe_http(server,pack_rel,required_format=104,opener=None):
    s=state_of(server,pack_rel,required_format);need(s['matches'] and s['required'],'Pack/config audit failed')
    # Only explicit CLI probe, no redirects and no cookies. Scope warnings still apply.
    opener=opener or urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    req=urllib.request.Request(s['url'].geturl(),headers={'Accept-Encoding':'identity','User-Agent':'NekoMC-PackDelivery/20'})
    h=hashlib.sha1();n=0;deadline=time.monotonic()+30
    with opener.open(req,timeout=10) as res:
        need(res.status==200,'Pack HTTP response not 200')
        need(res.headers.get('Content-Encoding','identity').lower()=='identity','Unexpected HTTP encoding')
        expected=s['info']['size']
        declared=res.headers.get('Content-Length')
        if declared is not None:need(declared.isdigit() and int(declared)==expected,'Wrong HTTP Content-Length')
        while True:
            need(time.monotonic()<deadline,'HTTP probe timed out')
            chunk=res.read(1024*1024)
            if not chunk:break
            n+=len(chunk);need(n<=expected and n<=MAX_ZIP,'HTTP pack exceeds local size');h.update(chunk)
    need(n==s['info']['size'] and h.hexdigest()==s['info']['sha1'],'Served pack differs from installed ZIP')
    return {'status':'PASS','bytes':n,'sha1':h.hexdigest(),'scope':s['scope'],'probe_from_current_machine_only':True,'external_delivery_verified':False}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('audit','stage','probe-http'):
        a=sub.add_parser(cmd);a.add_argument('--server',type=Path,required=True);a.add_argument('--pack-rel',default='pack/nekomc-clean.zip');a.add_argument('--format',type=int,default=104)
        if cmd=='stage':
            a.add_argument('--candidate',type=Path,required=True);a.add_argument('--stage',type=Path,required=True);a.add_argument('--sha256',required=True)
    for cmd in ('apply','rollback'):
        a=sub.add_parser(cmd);a.add_argument('--server',type=Path,required=True);a.add_argument('--stage',type=Path,required=True);a.add_argument('--server-stopped',action='store_true')
    a=p.parse_args(argv)
    try:
        if a.cmd=='audit':q=audit(a.server,a.pack_rel,a.format)
        elif a.cmd=='stage':q=stage(a.server,a.pack_rel,a.candidate,a.stage,a.sha256,a.format)
        elif a.cmd=='apply':q=apply_plan(a.stage,a.server,a.server_stopped)
        elif a.cmd=='rollback':q=rollback(a.stage,a.server,a.server_stopped)
        else:q=probe_http(a.server,a.pack_rel,a.format)
        print(json.dumps(q,ensure_ascii=False));return 0 if q['status']!='FAIL' else 2
    except (DeliveryError,OSError,zipfile.BadZipFile,json.JSONDecodeError,KeyError,ValueError) as e:
        print(json.dumps({'status':'FAIL','error':str(e)},ensure_ascii=False));return 2
if __name__=='__main__':raise SystemExit(main())

