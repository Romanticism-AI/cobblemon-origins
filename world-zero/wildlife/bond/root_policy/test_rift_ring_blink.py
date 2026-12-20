"""Compile/run the isolated F006/F007 effect policies against the exact rooted registry."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json
from audit_root_policy import PINS

HERE=Path(__file__).resolve().parent

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',type=Path,required=True)
    p.add_argument('--jdk',type=Path,required=True)
    a=p.parse_args()
    raw=a.catalog.read_bytes()
    if sha256(raw).hexdigest()!=PINS['catalog']:p.error('unreviewed Stage II catalog')
    rows=json.loads(raw)['registry']
    data=''.join(f"{r['id']}\tcobblemon:{r['species'].lower()}\t{r['class']}\n" for r in rows).encode('ascii')
    if sha256(data).hexdigest()!=PINS['manifest']:p.error('unreviewed root manifest')
    with TemporaryDirectory(prefix='origins-rift-blink-') as temp:
        root=Path(temp)
        manifest=root/'roots.tsv';manifest.write_bytes(data)
        run([str(a.jdk/'javac'),'-Werror','-Xlint:all','-proc:none','--release','21','-d',temp,
             *[str(HERE/(stem+'.java')) for stem in ('RootBondPolicy','TideSlidePolicy','RiftRingBlink','RiftRingBlinkTest','RattataSuckerPunch','RattataSuckerPunchTest','RiftBlinkCooldownLog','RiftBlinkCooldownLogTest')]],check=True,timeout=30)
        for test in ('RiftRingBlinkTest','RattataSuckerPunchTest','RiftBlinkCooldownLogTest'):
            run([str(a.jdk/'java'),'-cp',temp,'origins.partybond.root.'+test,str(manifest)],check=True,timeout=20)

if __name__=='__main__':main()
