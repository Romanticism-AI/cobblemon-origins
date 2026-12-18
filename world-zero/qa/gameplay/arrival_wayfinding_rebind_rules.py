"""Witness actual stock remaining trigger permit and the unchanged bound guard."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

MEMBERS = {
 'tick': 'ffff512c134afb7d88e68bf0c71f02c294f7face22798f579ae7daeeb5596320',
 'input': '9a733111471ebff07ff84d18409bf112b51df95c7ce52f89f77f2211e0101951',
}
STOCK='872386680739b16559e9d842c11d1b74400a7dce45331df92d269098bb06c97b'
TEXT='4bee5b9ead9a858d50e32e26c6c3ec05fa4dd193ffe601281217576f94ccf37c'
ROOT='data/origins_canonical_arrival/function/player/'


def witness(stock, candidate):
    checked=[]
    for path,sha in ((stock,STOCK),(candidate,TEXT)):
        if path.is_symlink() or not path.is_file() or sha256(path.read_bytes()).hexdigest()!=sha:
            raise ValueError('expected exact stock and reviewed text-only packs')
        with ZipFile(path) as pack:
            checked.append({fn:pack.read(ROOT+fn+'.mcfunction') for fn in MEMBERS})
    if checked[0]!=checked[1] or any(sha256(b).hexdigest()!=MEMBERS[fn] for fn,b in checked[0].items()):
        raise ValueError('exact original Arrival player lifecycle changed')
    tick=checked[0]['tick'].decode().splitlines()
    handle=checked[0]['input'].decode().splitlines()
    enable='execute if score @s owz_realm matches 0 if dimension minecraft:overworld if entity @s[x=-89.5,y=76,z=-100.5,distance=..6] run scoreboard players enable @s owca_input'
    dispatch='execute if score @s owca_input matches 1.. run function origins_canonical_arrival:player/input'
    guard='execute unless score @s owz_realm matches 0 run return run scoreboard players set @s owca_input 0'
    if not tick.index(enable)<tick.index(dispatch) or handle[1]!=guard or not all(
        handle.index(next(line for line in handle if ':choose/'+realm in line))>1
        for realm in ('articuno','zapdos','moltres')):
        raise ValueError('missing exact enable-before-dispatch and bound-before-choose lifecycle')
    return {'members':MEMBERS,'nativeEnablePrecedesDispatch':True,'onlyUnboundCanReEnable':True,
            'boundInputResetsAndReturnsBeforeChoose':True,'candidateChangesNeitherFunction':True}


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('stock',type=Path);a.add_argument('candidate',type=Path)
    print(json.dumps(witness(*vars(a.parse_args()).values()),sort_keys=True))
