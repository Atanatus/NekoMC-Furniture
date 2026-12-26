import json
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import delivery_guard as g


class Guard(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.st = self.root / "stage"
        self.st.mkdir()
        self.sp, self.sq = self.st / "a.zip", self.st / "a.json"
        self.op, self.oq = self.root / "a.zip", self.root / "a.json"
        with zipfile.ZipFile(self.sp, "w") as z:
            z.writestr("asset", b"fixture")
        self.hash = g.digest(self.sp)
        self.q = {"status":"PASS_OFFLINE", "pack_sha256":self.hash,
                  "pack_sha1":g.digest(self.sp,"sha1"),
                  "atlas_v32":{"error_count":0,"errors":[],"pack_sha256":self.hash}}
        self.write()

    def write(self):
        self.sq.write_text(json.dumps(self.q), encoding="utf-8")

    def commit(self):
        return g.publish_validated(self.sp,self.sq,self.op,self.oq)

    def absent(self):
        self.assertFalse(self.op.exists())
        self.assertFalse(self.oq.exists())

    def test_exact_bytes(self):
        self.assertEqual(self.commit(),self.hash)
        self.assertEqual(self.op.read_bytes(),self.sp.read_bytes())
        self.assertEqual(self.oq.read_bytes(),self.sq.read_bytes())

    def test_bad_atlas(self):
        self.q["atlas_v32"]["error_count"]=3;self.write()
        with self.assertRaises(ValueError):self.commit()
        self.absent()

    def test_qa_status(self):
        self.q["status"]="FAIL";self.write()
        with self.assertRaises(ValueError):self.commit()
        self.absent()

    def test_hash_mismatch(self):
        self.q["pack_sha256"]="0"*64;self.write()
        with self.assertRaises(ValueError):self.commit()
        self.absent()

    def test_atlas_hash_mismatch(self):
        self.q["atlas_v32"]["pack_sha256"]="f"*64;self.write()
        with self.assertRaises(ValueError):self.commit()
        self.absent()

    def test_sha1_mismatch(self):
        self.q["pack_sha1"]="f"*40;self.write()
        with self.assertRaises(ValueError):self.commit()
        self.absent()

    def test_invalid_zip(self):
        self.sp.write_bytes(b"not zip")
        self.q["pack_sha256"]=self.q["atlas_v32"]["pack_sha256"]=g.digest(self.sp)
        self.q["pack_sha1"]=g.digest(self.sp,"sha1");self.write()
        with self.assertRaises(zipfile.BadZipFile):self.commit()
        self.absent()

    def test_existing_pack(self):
        self.op.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):self.commit()
        self.assertEqual(self.op.read_bytes(),b"existing")
        self.assertFalse(self.oq.exists())

    def test_existing_qa(self):
        self.oq.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):self.commit()
        self.assertEqual(self.oq.read_bytes(),b"existing")
        self.assertFalse(self.op.exists())

    def test_first_link_failure(self):
        with patch.object(g.os,"link",side_effect=OSError("simulated failure")):
            with self.assertRaises(OSError):self.commit()
        self.absent()

    def test_second_link_failure(self):
        link=os.link
        def fail(s,d):
            if d==self.oq:raise OSError("second link failed")
            link(s,d)
        with patch.object(g.os,"link",side_effect=fail):
            with self.assertRaises(OSError):self.commit()
        self.absent()

    def test_race_pack(self):
        link=os.link
        def race(s,d):
            if d==self.op:d.write_bytes(b"racing pack")
            link(s,d)
        with patch.object(g.os,"link",side_effect=race):
            with self.assertRaises(FileExistsError):self.commit()
        self.assertEqual(self.op.read_bytes(),b"racing pack")
        self.assertFalse(self.oq.exists())

    def test_race_qa(self):
        link=os.link
        def race(s,d):
            if d==self.oq:d.write_bytes(b"racing QA")
            link(s,d)
        with patch.object(g.os,"link",side_effect=race):
            with self.assertRaises(FileExistsError):self.commit()
        self.assertEqual(self.oq.read_bytes(),b"racing QA")
        self.assertFalse(self.op.exists())

    def test_bad_staging(self):
        with self.assertRaises(ValueError):g.publish_validated(self.sp,self.sq,self.st/"out.zip",self.st/"out.json")
        self.absent()

    def test_cli(self):
        cmd=[sys.executable,"-B",str(Path(g.__file__)),"--staged-pack",str(self.sp),"--staged-qa",str(self.sq),"--output-pack",str(self.op),"--output-qa",str(self.oq)]
        r=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(r.stdout,f"PASS: {self.op} SHA256 {self.hash}\n")
        r=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(self.op.read_bytes(),self.sp.read_bytes())

    def test_cli_failed_audit(self):
        self.q["atlas_v32"]["error_count"]=1;self.write()
        cmd=[sys.executable,"-B",str(Path(g.__file__)),"--staged-pack",str(self.sp),"--staged-qa",str(self.sq),"--output-pack",str(self.op),"--output-qa",str(self.oq)]
        r=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(r.stdout,"")
        self.absent()

if __name__=="__main__":unittest.main()
