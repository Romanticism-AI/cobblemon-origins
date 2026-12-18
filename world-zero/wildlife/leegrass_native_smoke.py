"""No player or gameplay-hook vanilla/Fabric test of one pinned Leegrass Pidgey macro."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
from zipfile import ZipFile

from gustbreak_native_smoke import digest, run_beds
from leegrass_private_habitat import BED, NS, REGION, REGION_SHA

SEVEN='379b0f35761fc92763a9fd98a094c8759ba29c0dee1056cd92b2fc7e268eb13d'
OFF='7a2816a560f41e14d06c629b2b0c1bed3bfe1a466345c8ca39535f0530c3c522'
SITE={'leegrass':dict(ns=NS,bed=BED,root='Pidgey',level=2,wrong=('spearow',2))}


def install(root,terrain,pack):
    # Exact 42-region archive only; never take a session, player data or a gameplay addon.
    with ZipFile(BytesIO(digest(terrain.read_bytes(),SEVEN))) as containing:
        names=containing.namelist()
        if len(set(names))!=len(names):
            raise ValueError('Duplicate archive members')
        files=[n for n in names if re.fullmatch(r'region/r[.]-?\d+[.]-?\d+[.]mca',n)]
        if len(files)!=42:
            raise ValueError('Expected exact 42 physical regions')
        digest(containing.read(REGION),REGION_SHA)
        target=root/'fixture/region';target.mkdir(parents=True)
        for n in files:
            (target/Path(n).name).write_bytes(containing.read(n))
    name=f'data/{NS}/function/native_spawn.mcfunction'
    with ZipFile(BytesIO(digest(pack.read_bytes(),OFF))) as content:
        macro=content.read(name)
        proof=json.loads(content.read(NS.replace('_','-')+'-proof.json'))
        if (macro!=b'$spawnpokemon $(species) level=2 uncatchable\n'
                or proof['root']!='Pidgey' or proof['region_sha256']!=REGION_SHA
                or not proof['default_off'] or proof['rushwater_replaced'] is not False):
            raise ValueError('Expected exact dormant Pidgey proposal')
    target=root/'fixture/datapacks/command_fixture'
    shutil.rmtree(target)
    (target/name).parent.mkdir(parents=True)
    (target/'pack.mcmeta').write_text('{"pack":{"pack_format":48,"description":"Disposable exact Leegrass command-only smoke"}}')
    (target/name).write_bytes(macro)
    return {'leegrass':proof},len(files)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('cache','java','terrain','pack'):
        p.add_argument('--'+name,required=True,type=Path)
    p.add_argument('--accept-eula-for-this-fixture',action='store_true',required=True)
    a=p.parse_args()
    result,n=run_beds(a.cache,a.java,lambda root:install(root,a.terrain,a.pack),SITE)
    print(json.dumps(dict(schema='origins/leegrass-native-command-no-player/1',beds=result,regions=n,
      region_sha256=REGION_SHA,terrain_sha256=SEVEN,private_pack_sha256=OFF,clean_stop=True,
      zero_players=True,temporary_world_deleted=True,temporary_chunk_tickets_released=True,
      online_mode=True,empty_whitelist=True,authenticated_client_verified=False,
      natural_spawning_verified=False,wild_behavior_or_combat_verified=False),indent=2))


if __name__=='__main__':main()
