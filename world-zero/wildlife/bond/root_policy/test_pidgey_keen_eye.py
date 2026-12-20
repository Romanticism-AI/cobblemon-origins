"""Strict Java 21 rehearsal with the exact rooted registry and Stage II catalog."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json
from audit_root_policy import PINS
HERE=Path(__file__).resolve().parent
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--java',default='java');a=p.parse_args()
    raw=a.catalog.read_bytes()
    if sha256(raw).hexdigest()!=PINS['catalog']:p.error('unreviewed Stage II catalog')
    rows=json.loads(raw)['registry']
    data=''.join(f"{r['id']}\tcobblemon:{r['species'].lower()}\t{r['class']}\n" for r in rows).encode('ascii')
    if sha256(data).hexdigest()!=PINS['manifest']:p.error('unreviewed root manifest')
    with TemporaryDirectory(prefix='origins-pidgey-keen-') as d:
        root=Path(d);manifest=root/'roots.tsv';manifest.write_bytes(data)
        run([a.java,'-m','jdk.compiler/com.sun.tools.javac.Main','-Werror','-Xlint:all','-proc:none','-source','21','-target','21','-d',d,
             *[str(HERE/(n+'.java')) for n in ('RootBondPolicy','PidgeyKeenEye','PidgeyKeenEyeTest')]],check=True,timeout=30)
        run([a.java,'-cp',d,'origins.partybond.root.PidgeyKeenEyeTest',str(manifest),str(a.catalog.resolve())],check=True,timeout=20)
