"""Check all nine compiled solo-dungeon entrance witnesses against exact archived Anvil."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile
import sys

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD / name) for name in ('platform','continental','encounters/starter')]
from build_starter import SITES
from galespine_lee_spall import chunk_key, payload, records
from offline_anvil import parse_chunk

REVIEWED={
    '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6',
    '7995eb602a155b7ecf3bdf5ece4511f9e153eae31f8728e1dd72bafd1c2b471f',
}
BLOCK=re.compile(r'\bif block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_][a-z_0-9]*)\b')
ROOT='ORIGINS-Private-Rehearsal/'
SOLO='datapacks/ORIGINS-Canonical-Solo-Admission-OFF.zip'
ROOM='datapacks/ORIGINS-Canonical-Room-Authority-OFF.zip'


def literals(command,anchor):
    selected=[ln for ln in command.splitlines() if ln.endswith('run function origins_solo:permit')]
    if len(selected)!=1:
        raise ValueError('expected exactly one compiled physical gate')
    cells=[((int(x),int(y),int(z)), mat) for x,y,z,mat in BLOCK.findall(selected[0])]
    x,y,z=anchor
    if not (len(cells)==9 and len({p for p,m in cells})==9):
        raise ValueError('expected nine distinct physical checks')
    stands={(a,c) for (a,b,c),m in cells if b==y-1 and m!='minecraft:air'}
    if (x,z) not in stands or len(stands)!=3:
        raise ValueError('anchor missing from exact witness')
    expected={(a,b,c) for a,c in stands for b in range(y-1,y+2)}
    if {p for p,m in cells}!=expected or any(abs(a-x)>1 or abs(c-z)>1 or
           (b>=y and m!='minecraft:air') for (a,b,c),m in cells):
        raise ValueError('missing reviewed dry adjacent stance')
    return cells


def audit(path, *, terrain_overlays=None):
    seal=sha256(path.read_bytes()).hexdigest()
    if seal not in REVIEWED:
        raise ValueError('archived rehearsal not reviewed for offline geometry')
    terrain_overlays=terrain_overlays or {}
    if any(not re.fullmatch(r'region/r\.-?\d+\.-?\d+\.mca',k) for k in terrain_overlays):
        raise ValueError('invalid territory overlay member')
    outcomes=[]
    touched={}
    chunks={}
    with ZipFile(path) as z:
        solo_bytes=z.read(ROOT+SOLO)
        with ZipFile(BytesIO(z.read(ROOT+ROOM))) as q:
            rooms=json.loads(q.read('room-contract.json'))['rooms']
        with ZipFile(BytesIO(solo_bytes)) as q:
            active_load=json.loads(q.read('data/minecraft/tags/function/load.json'))['values']
            active_tick=json.loads(q.read('data/minecraft/tags/function/tick.json'))['values']
            if active_load or active_tick:
                raise ValueError('expected archived inert solo payload')
            for site,(_,realm,level) in sorted(SITES.items()):
                anchor=rooms[site]['anchors']['start']
                name=f'data/origins_solo/function/issue/{site}.mcfunction'
                source=q.read(name).decode()
                if not source.startswith('return 0\n'):
                    raise ValueError('expected inert issue function')
                checked=[]
                for pos,wanted in literals(source,anchor):
                    x,y,zp=pos
                    cx,cz=x//16,zp//16
                    name=f'{ROOT}region/r.{cx//32}.{cz//32}.mca'
                    if name not in touched:
                        local=name.removeprefix(ROOT)
                        native=terrain_overlays.get(local)
                        touched[name]=records(z.read(name) if native is None else native)
                    if (cx,cz) not in chunks:
                        try:
                            packet=touched[name][chunk_key(cx,cz)]
                        except KeyError as exc:
                            raise ValueError('witness chunk absent; cannot infer air') from exc
                        chunks[cx,cz]=parse_chunk(payload(packet),cx,cz)
                    got=chunks[cx,cz].get((x%16,y,zp%16),'minecraft:air')
                    checked.append({'block':pos,'required':wanted,'actual':got,'matches':got==wanted})
                outcomes.append({'site':site,'realmCode':realm,'minLevel':level,
                                 'anchor':anchor,'blocks':checked,'matches':all(r['matches'] for r in checked)})
    return {'schema':'origins/solo-entrance-geometry-audit/1','archive_sha256':seal,
            'inert_solo_pack_sha256':sha256(solo_bytes).hexdigest(),
            'matching_sites':sum(r['matches'] for r in outcomes),'sites':outcomes,
            'offline_terrain_overlay_sha256':{p:sha256(data).hexdigest() for p,data in sorted(terrain_overlays.items())},
            'client_connected':False,'admission_observed':False,'boss_checked':False}


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('archive',type=Path)
    cli.add_argument('report',type=Path)
    args=cli.parse_args()
    data=audit(args.archive)
    with args.report.open('x') as f:
        json.dump(data,f,indent=2)
        f.write('\n')
    print(f"{data['matching_sites']}/{len(data['sites'])} exact compiled entrances match native geometry")
    if data['matching_sites']!=len(data['sites']):
        raise SystemExit(1)
