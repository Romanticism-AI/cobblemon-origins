"""Exact 02c successor commercial input pack, separate from historical b24."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from iceglass_commercial_miner import GEOMETRY,REGION,CURRENT_GEOMETRY,verify_current_geometry,need
from iceglass_commercial_workface import compile_pack

ORIGINAL='f60e028563dfdac637116ddae1a17e1bfd5ebcf81375f29ca8ebb6c903968555'
META='origins-iceglass-commercial-input.json'
def h(v):return sha256(v).hexdigest()
def compile_current(raw):
    verify_current_geometry(raw);base=compile_pack();need(h(base)==ORIGINAL,'historical commercial input changed')
    with ZipFile(BytesIO(base)) as z:f={n:z.read(n) for n in z.namelist()}
    m=json.loads(f[META]);need((m['archive'],m['region'])==(GEOMETRY,REGION),'wrong old native site')
    m.update(archive=CURRENT_GEOMETRY,predecessorArchive=GEOMETRY,regionByteIdentical=True,active=False,nativeHostMounted=False,mutationAuthority=False)
    f[META]=json.dumps(m,sort_keys=True).encode()
    out=BytesIO()
    with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
        for k,v in sorted(f.items()):
            i=ZipInfo(k,(2026,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,v)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('geometry',type=Path);p.add_argument('out',type=Path);a=p.parse_args();data=compile_current(a.geometry.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    print(h(data))
