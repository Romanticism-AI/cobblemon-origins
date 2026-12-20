"""Run all exact named root-effect source regressions (historical filename)."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json
from audit_root_policy import PINS
from root_candidate_map import ROOT_CANDIDATES,exact_catalog,validate,coverage
HERE=Path(__file__).resolve().parent
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--java',default='java');a=p.parse_args()
    raw=a.catalog.read_bytes();rows=exact_catalog(raw);validate(rows)
    data=''.join(f"{r['id']}\tcobblemon:{r['species'].lower()}\t{r['class']}\n" for r in rows).encode('ascii')
    if sha256(data).hexdigest()!=PINS['manifest']:p.error('unreviewed root manifest')
    with TemporaryDirectory(prefix='origins-root-effects-') as d:
        root=Path(d);manifest=root/'roots.tsv';manifest.write_bytes(data)
        names=['RootBondPolicy']
        for name in ROOT_CANDIDATES.values():names.extend((name,name+'Test'))
        run([a.java,'-m','jdk.compiler/com.sun.tools.javac.Main','-Werror','-Xlint:all','-proc:none','-source','21','-target','21','-d',d,
             *[str(HERE/(name+'.java')) for name in names]],check=True,timeout=60)
        for name in ROOT_CANDIDATES.values():
            run([a.java,'-cp',d,'origins.partybond.root.'+name+'Test',str(manifest),str(a.catalog.resolve())],check=True,timeout=20)
    print(json.dumps(coverage(raw),sort_keys=True))
