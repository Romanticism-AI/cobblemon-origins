"""Mojang Java parser for the non-paying, no-hooks Ashford lower-wash fixture."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from export_minecraft import make_preset
from verify_with_minecraft import audit


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fixture',type=Path)
    p.add_argument('--native-input',type=Path,help='Copy hit debit/payment syntax only into disposable parser stub')
    p.add_argument('--java',default='java')
    p.add_argument('--server-jar',required=True,type=Path)
    args=p.parse_args()
    if not args.fixture.name.endswith('DO-NOT-INSTALL.zip'):
        p.error('Only a detached syntax fixture is allowed')
    with TemporaryDirectory(prefix='origins-ashford-wash-parser-') as tmp:
        stub=Path(tmp)/'offline-preset.zip'
        with ZipFile(args.fixture) as pack:
            if (any(n.startswith('data/minecraft/tags/function/') for n in pack.namelist()) or
                    any(b'spawnpokemon ' in pack.read(n) or b'item replace entity ' in pack.read(n)
                        or b'setblock ' in pack.read(n)
                        for n in pack.namelist() if n.endswith('.mcfunction'))):
                p.error('Fixture must have no hooks, native spawn, payment or ore placement')
            face=json.loads(pack.read('data/origins_ashford_wash/predicate/ore_face.json'))
        with ZipFile(stub,'x') as z:
            z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Offline parser fixture only'}}))
            z.writestr('data/origins_zero/worldgen/world_preset/void.json',json.dumps(make_preset()))
            z.writestr('data/origins_qa/advancement/wash_ore_face.json',json.dumps({'criteria':{
                'face':{'trigger':'minecraft:tick','conditions':{'player':[face]}}}}))
            if args.native_input:
                # Exact payment and placement lines, unreachable in a temporary
                # parser stub with no load/tick or command entry.
                with ZipFile(args.native_input) as native:
                    for name in ('ore/pay','operator/place_ore'):
                        raw=native.read(f'data/origins_ashford_wash/function/{name}.mcfunction')
                        z.writestr(f'data/origins_qa/function/wash/{name}.mcfunction',raw)
        audit(stub,args.java,args.server_jar,(args.fixture,))
