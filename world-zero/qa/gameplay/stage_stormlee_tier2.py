"""Copy the exact original Vanilla field save plus only the independent Tier II issuer."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from prepare import WORLD,prepare

BASE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
TIER='de4501de065ab4c841808d1918b393538615d65d9ff1cb3cecc801926bed5423'
NAME='ORIGINS-Stormlee-Herbalist-TierII-OFF.zip'
MARKER='Stormlee-Herbalist-TierII-Native.json'

def pin(p,expected):
    if p.is_symlink() or not p.is_file() or sha256(p.read_bytes()).hexdigest()!=expected:
        raise ValueError('Wrong exact Stormlee qualification fixture: '+p.name)

def stage(base,issuer,server_jar,root):
    pin(base,BASE);pin(issuer,TIER)
    with ZipFile(issuer) as q:
        m=json.loads(q.read('origins-stormlee-herbalist-tier2.json'))
        if m['archive']!=BASE or m['issuedCMD']!=423274 or not m['startsOff'] or not m['noHarvestProvider']:
            raise ValueError('Issuer does not match exact independent OFF scope')
    prepare(base,root,server_jar)
    p=root/WORLD/'datapacks'
    with (p/NAME).open('xb') as f:f.write(issuer.read_bytes())
    packs={f.name:sha256(f.read_bytes()).hexdigest() for f in sorted(p.iterdir())}
    r=root/WORLD/'region'
    regions={f.name:sha256(f.read_bytes()).hexdigest() for f in sorted(r.iterdir())}
    if len(regions)!=42 or len(packs)!=18:raise ValueError('Wrong isolated stock geometry and pack set')
    note=dict(base=BASE,issuer=TIER,bench=m['court'],benchPins=m['benchPins'],packs=packs,regions=regions,
              nativeServerStarted=False,backwaterLeaseIncluded=False,microsoftAuthenticationClaim=False)
    with (root/MARKER).open('x') as f:json.dump(note,f,indent=2,sort_keys=True);f.write('\n')


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for n in ('base','issuer','server-jar','root'):a.add_argument('--'+n,type=Path,required=True)
    stage(**vars(a.parse_args()))
