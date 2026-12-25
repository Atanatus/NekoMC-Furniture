from pathlib import Path
import json,tempfile,zipfile,socket,unittest
import ComplexDelivery as C
import PackDelivery as P
def zip(p,label,jar=False):
 with zipfile.ZipFile(p,'w') as z:
  if jar:z.writestr('plugin.yml','name: NekoMCFixture\nmain: probe.Test\nversion: 1');z.writestr('probe/Test.class',label)
  else:z.writestr('pack.mcmeta',json.dumps({'pack':{'min_format':104,'max_format':104,'description':label}}));z.writestr('assets/fixture/test.png',label)
def freeport():
 with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
class Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.r=Path(self.t.name);self.s=self.r/'server';self.s.mkdir();(self.s/'plugins').mkdir();(self.s/'pack').mkdir();(self.s/'world').mkdir();self.w=self.s/'world'/'level.dat';self.w.write_bytes(b'protected')
  self.p=self.s/'pack/nekomc-clean.zip';zip(self.p,'old');self.newpack=self.r/'new.zip';zip(self.newpack,'new')
  self.prop=self.s/'server.properties';self.port=freeport();self.web=freeport()
  while self.web==self.port:self.web=freeport()
  self.prop.write_text(f'server-ip=127.0.0.1\nserver-port={self.port}\nresource-pack=http://127.0.0.1:{self.web}/nekomc-clean.zip\nresource-pack-sha1={P.digest(self.p,"sha1")}\nrequire-resource-pack=true\nlevel-name=fixture\n')
  self.old=self.s/'plugins/NekoMCOld.jar';zip(self.old,'old',True);self.n1=self.r/'newold.jar';zip(self.n1,'new',True);self.n2=self.r/'extra.jar';zip(self.n2,'extra',True);self.extra=self.s/'plugins/NekoMCExtra.jar'
  self.stage=self.r/'stage';self.man=self.r/'manifest.json'
  self.man.write_text(json.dumps({'schema':1,'pack':{'source':'new.zip','sha256':P.digest(self.newpack),'allowed_old':[P.digest(self.p)]},'plugins':[{'target':self.old.name,'source':self.n1.name,'sha256':P.digest(self.n1),'allowed_old':[P.digest(self.old)]},{'target':self.extra.name,'source':self.n2.name,'sha256':P.digest(self.n2),'allowed_old':[None]}]}))
  self.before=(P.digest(self.p),P.digest(self.prop),P.digest(self.old))
 def tearDown(self):
  self.assertEqual(self.w.read_bytes(),b'protected');self.t.cleanup()
 def original(self):self.assertEqual((P.digest(self.p),P.digest(self.prop),P.digest(self.old)),self.before);self.assertFalse(self.extra.exists())
 def staging(self):self.assertEqual(C.audit(self.s,self.man)['status'],'PASS');C.stage_bundle(self.s,self.man,self.stage);self.original()
 def test_success_rollback_idempotent(self):
  self.staging();self.assertEqual(C.apply(self.s,self.stage,True)['status'],'INSTALLED');self.assertEqual(P.digest(self.old),P.digest(self.n1));self.assertEqual(P.digest(self.extra),P.digest(self.n2));self.assertEqual(P.digest(self.p),P.digest(self.newpack));self.assertEqual(C.apply(self.s,self.stage,True)['status'],'ALREADY_APPLIED');self.assertEqual(C.rollback(self.s,self.stage,True)['status'],'RESTORED');self.original()
 def test_confirmation(self):
  self.staging()
  with self.assertRaises(P.DeliveryError):C.apply(self.s,self.stage)
  self.original()
 def test_active_port(self):
  self.staging()
  with socket.socket() as sock:
   sock.bind(('127.0.0.1',self.port));sock.listen(1)
   with self.assertRaises(P.DeliveryError):C.apply(self.s,self.stage,True)
  self.original()
 def test_unknown_installed_plugin(self):
  self.old.write_bytes(b'unknown')
  with self.assertRaises(P.DeliveryError):C.audit(self.s,self.man)
 def test_tamper_after_stage(self):
  self.staging();self.extra.write_bytes(b'other')
  with self.assertRaises(P.DeliveryError):C.apply(self.s,self.stage,True)
  self.assertEqual(self.extra.read_bytes(),b'other')
 def test_failure_after_new_plugin(self):
  self.staging();orig=P.atomic_copy
  def fail(src,dst,*args):
   if dst==self.p:raise OSError('synthetic pack failure')
   return orig(src,dst,*args)
  P.atomic_copy=fail
  try:
   with self.assertRaises(OSError):C.apply(self.s,self.stage,True)
  finally:P.atomic_copy=orig
  self.original()
 def test_bad_path(self):
  m=json.loads(self.man.read_text());m['plugins'][0]['target']='../world/a.jar';self.man.write_text(json.dumps(m))
  with self.assertRaises(P.DeliveryError):C.audit(self.s,self.man)
 def test_rollback_external(self):
  self.staging();C.apply(self.s,self.stage,True);self.extra.write_bytes(b'other')
  with self.assertRaises(P.DeliveryError):C.rollback(self.s,self.stage,True)
  self.assertEqual(self.extra.read_bytes(),b'other')
if __name__=='__main__':unittest.main(verbosity=2)

