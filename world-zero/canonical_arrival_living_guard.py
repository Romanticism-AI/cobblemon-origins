"""Exact private V2 text fixture plus one low-health timing guard; no default activation."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from argparse import ArgumentParser
import json
from canonical_arrival import NS, RESPAWN_DISPATCH, write

PRIOR='4bee5b9ead9a858d50e32e26c6c3ec05fa4dd193ffe601281217576f94ccf37c'
TICK=f'data/{NS}/function/player/tick.mcfunction'
OLD=f'execute if score @s owca_death matches 1.. if entity @s[nbt={{DeathTime:0s}}] run function {NS}:player/respawn'
NEW=RESPAWN_DISPATCH

def revise_tick(original):
    cmds=original.splitlines()
    if cmds.count(OLD)!=1 or not cmds or cmds[-1]!=OLD or not original.endswith('\n'):
        raise ValueError('exact terminal canonical respawn dispatch required')
    return original[:-len(OLD)-1]+NEW+'\n'

def build(prior, out):
    if sha256(prior.read_bytes()).hexdigest()!=PRIOR:
        raise ValueError('use exact scoped text fixture, not a different arrival or previously modified pack')
    with ZipFile(prior) as z:
        if len(set(z.namelist()))!=len(z.namelist()) or z.testzip():
            raise ValueError('corrupt input pack')
        original={p:z.read(p).decode() for p in z.namelist()}
    revised=dict(original)
    revised[TICK]=revise_tick(original[TICK])
    if [p for p in revised if original[p]!=revised[p]]!=[TICK]:
        raise ValueError('selector change escaped one dispatch line')
    write(out,revised)
    with ZipFile(out) as z:
        if {p for p in z.namelist() if z.read(p)!=original[p].encode()}!={TICK}:
            raise ValueError('final pack differs beyond terminal guard')
    return {'sourcePackSha256':PRIOR,'candidateSha256':sha256(out.read_bytes()).hexdigest(),
            'changedMembers':[TICK],'changedTerminalLineCount':1,'armedByDefault':False,'mounted':False,
            'nativeResult':None,'changesBattleAuthority':False,'changesDeathCounterDefinition':False}

if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('prior',type=Path);a.add_argument('out',type=Path)
    args=a.parse_args()
    print(json.dumps(build(args.prior,args.out),indent=2))
