"""Offline Mojang parser for fresh deferred-wear commands; synthetic locations only."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from export_minecraft import make_preset
from gathering_wear_candidate import use_fresh_stock
from test_canonical_deferred_gathering import stage
from verify_with_minecraft import audit


def verify(java,server_jar):
    with TemporaryDirectory(prefix='origins-deferred-gathering-') as temp:
        root=Path(temp)
        packs=stage(root)
        use_fresh_stock(packs)
        core=root/'SYNTHETIC-PARSER-CORE-DO-NOT-INSTALL.zip'
        with ZipFile(core,'x') as z:
            z.writestr('pack.mcmeta','{"pack":{"pack_format":48,"description":"Offline parser fixture only"}}')
            z.writestr('data/origins_zero/worldgen/world_preset/void.json',json.dumps(make_preset()))
            # These unrelated authorization functions return false. Do not
            # silently generate stubs for any new missing dependency.
            for namespace,name in (('origins_canonical_arrival','pad/zapdos'),
                                   ('origins_canonical_class','eligible/starter_slot_1')):
                z.writestr(f'data/{namespace}/function/{name}.mcfunction','return 0\n')
        audit(core,java,server_jar,packs)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--java',default='java')
    p.add_argument('--server-jar',type=Path)
    args=p.parse_args()
    verify(args.java,args.server_jar)
