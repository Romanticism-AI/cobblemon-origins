"""Build a separate negative-control Fabric jar; no launch or activation."""
import argparse
from hashlib import file_digest
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--loader', required=True, type=Path)
p.add_argument('--javac', required=True)
p.add_argument('--out', required=True, type=Path)
a = p.parse_args()
with a.loader.open('rb') as f:
    if file_digest(f,'sha256').hexdigest() != 'd0c5a082e07410aaff9de7ab196aa6b4236002870f9ba3ad5c1260fcce5110ad':
        p.error('expected exact tested Fabric Loader 0.20.1')
here = Path(__file__).resolve().parent
with TemporaryDirectory() as tmp:
    classes = Path(tmp)
    subprocess.run([a.javac,'-Werror','-Xlint:all','--release','21','-cp',str(a.loader),'-d',tmp,
                    str(here.parent/'WildDropEndObserver.java'),str(here.parent/'NativeBattleEndIngress.java'),str(here/'UncertifiedWildBoot.java'),
                    *(str(here.parent/'signed_population'/f'SignedPopulation{name}.java') for name in
                      ('Site','Journal','IdentityFence','CaptureExclusion','DefeatEligibility','BoundDefeat','LateMap','FinalMap'))],check=True)
    with ZipFile(a.out,'x') as z:
        for file in [*sorted(classes.rglob('*.class')),here/'fabric.mod.json']:
            name = file.name if file.suffix=='.json' else file.relative_to(classes).as_posix()
            z.writestr(ZipInfo(name,date_time=(2026,1,1,0,0,0)),file.read_bytes(),compress_type=ZIP_DEFLATED)
