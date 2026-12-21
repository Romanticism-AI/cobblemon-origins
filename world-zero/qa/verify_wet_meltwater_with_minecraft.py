"""Read generated regions through the exact vanilla 1.21.1 reader without a server."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from verify_with_minecraft import server, SERVER_SHA256, JAR_PATH

REGION=re.compile(r'region/r[.](-?\d+)[.](-?\d+)[.]mca\Z')

def audit(artifact,java,pinned=None):
    if hashlib.sha256(artifact.read_bytes()).hexdigest()not in {"8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994","ff1045fb959a24defacbd2a8f0eecdb484b4aef0d8f0f9dc5e8ac326edb124a4","e5058df14d43bfac22fe8a80359e12ae334547c23943db8b54af2d1c97027364","cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e","050782df22c3d157785c9c7565f1fea55e44c08cdedfcc57039760c89f26cb0a","68cd2e4596de86fe3f2771a898f971aa4be11f64450424f68a9cbb364b4b636a","299b147cc79ccc688ad8a3191629c80b9e25c311483c7774561cff343fccd402","6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba"}:raise ValueError("Exact wet candidate required")
    # The stock reader runs from a fresh directory. A caller's chosen
    # relative launcher path is relative to the caller, not that directory.
    java=os.fspath(java)
    if os.sep in java:
        java=str(Path(java).resolve(strict=True))
    bundle=pinned.read_bytes() if pinned else server()
    if hashlib.sha256(bundle).hexdigest()!=SERVER_SHA256:
        raise ValueError('Expected pinned Mojang 1.21.1 server bundle')
    with tempfile.TemporaryDirectory(prefix='origins-offline-native-') as w:
        root=Path(w)
        jar=root/'bundle.jar';jar.write_bytes(bundle)
        with ZipFile(jar) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
        with ZipFile(artifact) as z:
            names=z.namelist()
            if len(names)!=len(set(names)):raise ValueError('Duplicate Anvil archive members')
            r=json.loads(z.read('geometry-receipt.json'))
            if r['schema']!='origins.world-zero.offline-anvil-receipt.v1':raise ValueError('Wrong receipt type')
            if set(names)!={'README.txt','geometry-receipt.json',*r['regions']}:
                raise ValueError('Archive members do not match geometry-only receipt')
            for n in r['regions']:
                if not REGION.fullmatch(n) or z.getinfo(n).file_size>270_000_000:raise ValueError('Untrusted region name/size')
                raw=z.read(n)
                if hashlib.sha256(raw).hexdigest()!=r['regions'][n]['sha256']:raise ValueError('Region checksum mismatch')
                dest=root/n;dest.parent.mkdir(exist_ok=True);dest.write_bytes(raw)
            (root/'geometry-receipt.json').write_text(json.dumps(r))
        source=Path(__file__).resolve().with_name('VanillaWetMeltwaterAudit.java')
        subprocess.run([java,'-Xmx1000m','-cp',os.pathsep.join(cp),str(source),str(root)],cwd=root,check=True,timeout=180)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('--java',default='java')
    p.add_argument('--server-jar',type=Path)
    a=p.parse_args()
    audit(a.archive,a.java,a.server_jar)
