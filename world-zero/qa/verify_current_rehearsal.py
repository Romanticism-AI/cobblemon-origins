"""Independently bind the current unopened world to its exact producer inputs.

A self-consistent edited Trial-Verification.json is not independent evidence.
This verifier compares every embedded payload to the separately regenerated,
content-addressed terrain and runtime, and never opens a Minecraft server.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from rehearsal_doctor import inspect
from build_private_rehearsal_save import REGION, WORLD, CFG
from private_rehearsal_policy import PACKS

TERRAIN = '7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
RUNTIME = 'd1be49b99360a0a124b176f58436a1b18efe9abccacf3e48d7531e1a8313fa6d'
REHEARSAL = 'cbe3e092444c7a75544a20d1519de581206b88ec5c4f48fae67b274b7398ef44'
TOP = {'World-Region-SHA256.json', 'server.properties.example', 'whitelist.json.example',
       'LEEME.txt', 'RECORRIDO.txt', 'PROTOCOLO-PRIVADO.md', 'Trial-Verification.json',
       'Region-Preview-Verification.json', WORLD+'/level.dat'}

def need(condition, reason):
    if not condition:
        raise ValueError(reason)

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def members(z, maximum):
    rows=z.infolist()
    names={r.filename for r in rows}
    need(len(names)==len(rows) and sum(r.file_size for r in rows)<=maximum,
         'duplicate or oversized archive')
    need(all(not r.is_dir() and not stat.S_ISLNK(r.external_attr >> 16)
             and all(x not in ('', '.', '..') for x in r.filename.split('/'))
             and '\\' not in r.filename for r in rows), 'unsafe archive member')
    return names

def payloads(world, terrain, runtime, proof):
    tn=members(terrain,96_000_000)
    rn=members(runtime,35_000_000)
    wn=members(world,96_000_000)
    regions={n for n in tn if REGION.fullmatch(n)}
    need(len(regions)==42, 'expected 42 independent region payloads')
    packs={'datapacks/'+x for x in PACKS}
    need(packs=={n for n in rn if n.startswith('datapacks/')},'runtime pack inventory')
    expected=TOP | {WORLD+'/'+n for n in (regions|packs)}
    need(wn==expected,'extra or missing rehearsal member')
    for n in sorted(regions):
        need(world.read(WORLD+'/'+n)==terrain.read(n),'region differs from independent source: '+n)
    for n in sorted(packs):
        need(world.read(WORLD+'/'+n)==runtime.read(n),'runtime pack differs from independent source: '+n)
    need(world.read('Trial-Verification.json')==runtime.read('Trial-Verification.json'),
         'runtime proof differs from independent source')
    need(world.read('Region-Preview-Verification.json')==proof,'terrain proof differs from independent source')
    expected_index={n:sha256(terrain.read(n)).hexdigest() for n in regions}
    need(json.loads(world.read('World-Region-SHA256.json'))==
         {'source_archive_sha256':TERRAIN,'regions':expected_index}, 'region index disagrees')
    need(world.read('server.properties.example')==''.join(f'{k}={v}\n' for k,v in CFG.items()).encode()
         and world.read('whitelist.json.example')==b'[]\n','non-pristine server defaults')
    return len(regions),len(packs)

def verify(world,terrain,runtime,proof):
    need(digest(terrain)==TERRAIN and digest(runtime)==RUNTIME and digest(world)==REHEARSAL,
         'current exact source or rehearsal revision required')
    raw=proof.read_bytes()
    record=json.loads(raw)
    need(record['sha256']==TERRAIN and record['native_minecraft_decode'] is True,
         'independent native map proof required')
    with ZipFile(world) as w, ZipFile(terrain) as t, ZipFile(runtime) as r:
        regions,packs=payloads(w,t,r,raw)
        with TemporaryDirectory(prefix='origins-current-unopened-') as d:
            root=Path(d)
            w.extractall(root)
            for name in ('server.properties','whitelist.json'):
                (root/name).write_bytes((root/(name+'.example')).read_bytes())
            result=inspect(root)
    need(not result['whitelist_configured'] and not result['campaign_ready'], 'unexpected declared authority')
    return dict(result, schema='origins/current-rehearsal-independent/1',
                archive_sha256=REHEARSAL,canonical_runtime_sha256=RUNTIME,
                independent_regions=regions,independent_packs=packs,
                server_started=False,eula_created=False,world_installed=False)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('world','terrain','runtime','proof'):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    print(json.dumps(verify(a.world,a.terrain,a.runtime,a.proof),indent=2))
