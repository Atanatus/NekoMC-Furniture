"""Publish a verified pack and its QA without clobbering existing artifacts.

Both staging files must be privately prepared on the output filesystem. The QA
is the commit marker and is linked last. No copy or replace fallback.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import stat
import sys
import zipfile


def digest(path, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def regular(path):
    s = path.lstat()
    if not stat.S_ISREG(s.st_mode):
        raise ValueError(f"Not a regular staging file: {path.name}")
    return s


def vacant(path):
    # lstat also detects dangling symlinks, unlike exists().
    try:
        path.lstat()
    except FileNotFoundError:
        return
    raise FileExistsError(f"Output already exists: {path.name}")


def check_paths(staged_pack, staged_qa, out_pack, out_qa):
    ps = tuple(Path(p) for p in (staged_pack, staged_qa, out_pack, out_qa))
    sp, sq, op, oq = ps
    for p in (sp, sq):
        regular(p)
    parent = op.parent.resolve(strict=True)
    if oq.parent.resolve(strict=True) != parent:
        raise ValueError("Both output files must share an existing directory")
    if os.path.normcase(op.name) == os.path.normcase(oq.name):
        raise ValueError("Output names must differ")
    if os.path.samefile(sp, sq):
        raise ValueError("Staging files must differ")
    if sp.parent.resolve(strict=True) != sq.parent.resolve(strict=True):
        raise ValueError("Staging files must share a private staging directory")
    stage = sp.parent.resolve(strict=True)
    if stage == parent or not stage.is_relative_to(parent):
        raise ValueError("Staging must be in a subdirectory of output directory")
    for p in (op, oq):
        vacant(p)
    return sp, sq, op, oq


def validate(staged_pack, staged_qa, atlas_key):
    if staged_qa.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("QA exceeds size limit")
    q = json.loads(staged_qa.read_text(encoding="utf-8"))
    if not isinstance(q, dict) or q.get("status") not in ("PASS", "PASS_OFFLINE"):
        raise ValueError("Final QA status is not PASS")
    a = q.get(atlas_key)
    if not isinstance(a, dict) or type(a.get("error_count")) is not int or a["error_count"] != 0:
        raise ValueError("Atlas audit missing or failed")
    if a.get("errors", []) != []:
        raise ValueError("Atlas findings inconsistent with PASS")
    h = digest(staged_pack)
    if q.get("pack_sha256") != h or a.get("pack_sha256") != h:
        raise ValueError("Pack SHA256 mismatch with QA/atlas")
    if "pack_sha1" in q and q["pack_sha1"] != digest(staged_pack, "sha1"):
        raise ValueError("Pack SHA1 mismatch with QA")
    with zipfile.ZipFile(staged_pack) as z:
        names = z.namelist()
        if not names or len(set(names)) != len(names) or z.testzip() is not None:
            raise ValueError("Invalid ZIP entries or CRC")
    return h


def sync_file(path):
    # Close writers before publication. Flush regular file data; no claim of
    # crash-durable pair commit or directory fsync across operating systems.
    with path.open("r+b") as f:
        os.fsync(f.fileno())


def publish_validated(staged_pack, staged_qa, out_pack, out_qa, *, atlas_key="atlas_v32"):
    sp, sq, op, oq = check_paths(staged_pack, staged_qa, out_pack, out_qa)
    h = validate(sp, sq, atlas_key)
    sync_file(sp)
    sync_file(sq)
    linked = False
    try:
        os.link(sp, op)  # Atomic no-clobber; hard links supported by NTFS etc.
        linked = True
        os.link(sq, oq)  # The QA is the commit marker.
    except BaseException:
        if linked:
            # Only unlink our own file. Not designed for an untrusted process
            # mutating the output directory concurrently with rollback.
            try:
                if os.path.samefile(sp, op):
                    op.unlink()
                else:
                    raise RuntimeError("Rollback refused: pack identity changed")
            except FileNotFoundError:
                pass
        raise
    return h


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("staged-pack", "staged-qa", "output-pack", "output-qa"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--atlas-key", default="atlas_v32")
    a = p.parse_args()
    try:
        h = publish_validated(a.staged_pack, a.staged_qa, a.output_pack, a.output_qa,
                              atlas_key=a.atlas_key)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: {a.output_pack} SHA256 {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
