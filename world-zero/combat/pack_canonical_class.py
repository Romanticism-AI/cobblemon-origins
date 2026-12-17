"""Build a deterministic, dormant canonical class add-on. Never edit a save."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

p=ArgumentParser(description=__doc__)
p.add_argument('--catalog',type=Path,required=True)
p.add_argument('--arrival-proof',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
data=json.loads(check_output(['node',str(Path(__file__).with_name('canonical_class.mjs').resolve()),
                               str(a.catalog),str(a.arrival_proof)]))
with ZipFile(a.out,'x') as z:
    for path,value in sorted(data.items()):
        z.writestr(ZipInfo(path,date_time=(2026,1,1,0,0,0)),value,compress_type=ZIP_DEFLATED,compresslevel=9)
print(sha256(a.out.read_bytes()).hexdigest())
