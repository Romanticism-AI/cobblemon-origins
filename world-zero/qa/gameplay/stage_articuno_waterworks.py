"""Stage exact Twelve Fields Vanilla protocol fixture; never start Java."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from prepare import WORLD,prepare

BASE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
GEOMETRY='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
ADDON='067224aad9c3e52f8dc3dd62d3d0da11b1c491bae7a2659e513e445dd5ac3107'
REPORT='13efc25694fca234103f9a0ab51b49b77d6e81a4214ca09205b0da9bb0df91f6'
NAME='ORIGINS-Articuno-Waterworks-OFF.zip'
MARKER='Waterworks-Twelve-Fields.json'

def exact(path,pin):
    if not path.is_file() or path.is_symlink() or sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError(f'Wrong pinned Waterworks fixture input: {path.name}')

def stage(base,geometry,addon,report,server_jar,root):
    for p,h in ((base,BASE),(geometry,GEOMETRY),(addon,ADDON),(report,REPORT)):exact(p,h)
    views=json.loads(report.read_text())
    if views['geometry']!=GEOMETRY or views['runtimeTested']:raise ValueError('Wrong physical survey')
    with ZipFile(geometry) as z,ZipFile(addon) as pack:
        d=json.loads(z.read('geometry-receipt.json'))
        names=set(d['regions'])
        if len(names)!=42 or set(z.namelist())!=names|{'README.txt','geometry-receipt.json'}:
            raise ValueError('Expected exact 42-region geometry-only ZIP')
        if json.loads(pack.read('waterworks-survey.json'))!=views:
            raise ValueError('Scope manifest differs from exact add-on')
        prepare(base,root,server_jar)
        regions={n:d['regions'][n]['sha256'] for n in sorted(names)}
        for n,h in regions.items():
            raw=z.read(n)
            if sha256(raw).hexdigest()!=h:raise ValueError(f'Wrong region: {n}')
            (root/WORLD/n).write_bytes(raw)
    if {f'region/{p.name}' for p in (root/WORLD/'region').iterdir()}!=names:
        raise ValueError('Extra or absent region after composition')
    packdir=root/WORLD/'datapacks'
    with (packdir/NAME).open('xb') as f:f.write(addon.read_bytes())
    packs={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(packdir.iterdir())}
    state=dict(base=BASE,geometry=GEOMETRY,pack=ADDON,survey=REPORT,regions=regions,packs=packs,
               views=views['observations'],nativeServerStarted=False,noAuthClaim=True)
    with (root/MARKER).open('x') as f:json.dump(state,f,indent=2,sort_keys=True);f.write('\n')
    return state

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','geometry','addon','report','server-jar','root'):p.add_argument('--'+n,type=Path,required=True)
    stage(**vars(p.parse_args()))
