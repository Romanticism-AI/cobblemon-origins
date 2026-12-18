"""Trace stock native always-run load initializers from the exact staged ZIPs."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

WORLD='ORIGINS-Private-Rehearsal'
WORKSHOPS='ORIGINS-Canonical-Workshops-OFF.zip'
LEVEL='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
MARKER='4c7b48055b6a93fb5f2bdab5e7d7f22d4f01ee7e1baf2e991af1c2e1f586222a'
WORKSHOPS_SHA='aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562'
GATES=Path(__file__).with_name('arrival_wayfinding_bootstrap_gates.json')
ADD=re.compile(r'^scoreboard objectives add (\w+) \w+(?: .*)?$')
SET=re.compile(r'^scoreboard players set (#[\w]+) (\w+) 0$')
CALL=re.compile(r'^function ([a-z0-9_]+):([a-z0-9_/]+)$')
SPECIAL=('#skinning','owrp_gate')


def audit(root):
    base=root/WORLD/'datapacks'
    plan=json.loads(GATES.read_text())
    wanted=[tuple(row) for row in plan['initializedZero']]
    if len(wanted)!=len(set(wanted)) or tuple(plan['intentionallyUninitializedHolder'])!=SPECIAL:
        raise ValueError('Unexpected gate audit contract')
    marker_path=root/'Waterworks-Twelve-Fields.json'
    level_path=root/WORLD/'level.dat'
    if any(p.is_symlink() or not p.is_file() or sha256(p.read_bytes()).hexdigest()!=pin
           for p,pin in ((marker_path,MARKER),(level_path,LEVEL))):
        raise ValueError('Expected exact Twelve marker and baseline level.dat')
    marker=json.loads(marker_path.read_text())
    pins=marker['packs']
    if len(pins)!=18 or set(pins)!={p.name for p in base.iterdir()} or pins.get(WORKSHOPS)!=WORKSHOPS_SHA:
        raise ValueError('Expected exact 18-pack stage')
    files={}
    roots=[]
    references=[]
    for p in sorted(base.iterdir()):
        if p.is_symlink() or not p.is_file() or sha256(p.read_bytes()).hexdigest()!=pins[p.name]:
            raise ValueError(f'Mismatched exact stage pack {p.name}')
        with ZipFile(p) as z:
            if len(z.namelist())!=len(set(z.namelist())):
                raise ValueError('Duplicate pack entry')
            load='data/minecraft/tags/function/load.json'
            if load in z.namelist():
                roots.extend(tuple(key.split(':',1)) for key in json.loads(z.read(load))['values'])
            for name in z.namelist():
                member=re.fullmatch(r'data/([a-z0-9_]+)/function/([a-z0-9_/]+)\.mcfunction',name)
                if not member: continue
                key=member.groups()
                if key in files: raise ValueError('Unexpected competing function definition')
                seq=z.read(name).decode().splitlines()
                files[key]=(p.name,seq)
                references.extend((p.name,':'.join(key),i+1,line) for i,line in enumerate(seq)
                                  if re.search(r'(?<![\w#])#skinning\b',line))
    definitions, pending, verified={},{},{}
    def trace(key,chain):
        if key in chain: raise ValueError('Startup initializer cycle')
        pack,seq=files[key]
        for index,line in enumerate(seq,1):
            if re.match(r'^return\b',line): return
            site={'pack':pack,'function':':'.join(key),'line':index}
            if m:=CALL.fullmatch(line):
                trace(m.groups(),[*chain,key])
            elif m:=ADD.fullmatch(line):
                item=m.group(1)
                if item in {x[1] for x in wanted}|{SPECIAL[1]}:
                    if item in definitions: raise ValueError(f'Competing audited objective initializer: {item}')
                    definitions[item]=site
            elif m:=SET.fullmatch(line):
                pair=m.groups()
                if pair not in wanted and pair!=SPECIAL: continue
                target=verified if pair[1] in definitions else pending
                if pair in target: raise ValueError(f'Unexpected second initializer {pair}')
                target[pair]=site
    for k in roots: trace(k,[])
    if set(verified)!=set(wanted) or set(pending)!={SPECIAL}:
        raise ValueError('Bootstrap must initialize every real holder and no Skinning holder')
    special=pending[SPECIAL]
    definition=definitions[SPECIAL[1]]
    if (special['pack']!=WORKSHOPS or definition['pack']!=WORKSHOPS or
        special['function']!=definition['function'] or special['line']>=definition['line'] or
        references!=[(WORKSHOPS,special['function'],special['line'],'scoreboard players set #skinning owrp_gate 0')]):
        raise ValueError('Skinning must have exactly one discarded pre-definition write, with no other hooks/actions')
    return {'exactWorkshopSha256':WORKSHOPS_SHA,'explicitZeroBootstrapGates':[
        {'holder':h,'objective':o,'initializer':verified[(h,o)],'definition':definitions[o]} for h,o in wanted],
        'exactAbsentHolder':{'holder':SPECIAL[0],'objective':SPECIAL[1],'attempt':special,'definition':definition,
                             'otherReferences':0,'hasNativeProducer':False}}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('root',type=Path)
    print(json.dumps(audit(p.parse_args().root),sort_keys=True))
