"""One licensed, no-player Fabric command-and-location smoke on the exact Gustbreak regions."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from time import monotonic, sleep
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from gustbreak_private_habitats import GUST, NATIVE, REGION, SITES
from native_spawn_smoke import Console, stage

SEALED='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
BASE='4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
PINS={'moss-lee':'055230466a808e37cac47a3d0e567d91ea5f2dca1852811a46c47915414a5c98',
      'basalt-shoulder':'56a5139b87762e8e047ca786286e20b80579aacafde8737369dc596076970904'}
PREFIX='ORIGINS-Private-Rehearsal/'


def digest(data,expected):
    if sha256(data).hexdigest()!=expected:
        raise ValueError('Exact Gustbreak fixture digest mismatch')
    return data


def install(root,sealed,gust,packs):
    # Regions only: no player state, progression commands, trigger/gate pack or existing save metadata.
    with ZipFile(BytesIO(digest(sealed.read_bytes(),SEALED))) as z, ZipFile(BytesIO(digest(gust.read_bytes(),GUST))) as g:
        digest(z.read(PREFIX+REGION),BASE)
        region=root/'fixture/region'
        region.mkdir(parents=True)
        count=0
        for n in z.namelist():
            if not re.fullmatch(PREFIX+r'region/r[.]-?\d+[.]-?\d+[.]mca',n):continue
            (region/Path(n).name).write_bytes(digest(g.read(REGION),NATIVE) if n==PREFIX+REGION else z.read(n))
            count+=1
    macro_root=root/'fixture/datapacks/command_fixture'
    shutil.rmtree(macro_root)
    macro_root.mkdir()
    (macro_root/'pack.mcmeta').write_text('{"pack":{"pack_format":48,"description":"Gustbreak disposable macro-only readback"}}')
    proofs={}
    for key,src in packs.items():
        cfg=SITES[key]; name=f"data/{cfg['ns']}/function/native_spawn.mcfunction"
        with ZipFile(BytesIO(digest(src.read_bytes(),PINS[key]))) as pack:
            macro=pack.read(name)
            if macro!=f"$spawnpokemon $(species) level={cfg['level']} uncatchable\n".encode():
                raise ValueError('Unreviewed native spawn macro')
            proof=json.loads(pack.read(cfg['ns'].replace('_','-')+'-proof.json'))
            if proof['archive_digest']!=NATIVE or proof['root']!=cfg['root'] or proof['level']!=cfg['level']:
                raise ValueError('Wrong signed bed receipt')
        target=macro_root/name;target.parent.mkdir(parents=True)
        target.write_bytes(macro)
        proofs[key]=proof
    return proofs,count


def ticket_pattern(x,z):
    x0,z0,x1,z1=(x-2)//16,(z-2)//16,(x+2)//16,(z+2)//16
    chunks=(x1-x0+1)*(z1-z0+1)
    marker=(f'Marked chunk [{x0}, {z0}] in minecraft:overworld' if chunks==1 else
            f'Marked {chunks} chunks in minecraft:overworld from [{x0}, {z0}] to [{x1}, {z1}]')
    return re.escape((marker+' to be force loaded').encode())


def inspect(c,proofs,sites=SITES, *, cleanup=None):
    zero=rb'There are 0 of a max of 20 players online: ?'
    c.command('list',zero)
    c.command('gamerule doMobSpawning false',rb'Gamerule doMobSpawning is now set to: false')
    c.command('scoreboard objectives add oz_spawn_count dummy',rb'Created new objective .*')
    result={}
    for index,(key,proof) in enumerate(proofs.items()):
        cfg=sites[key]; x,y,z=cfg['bed']
        spawn=f"execute in minecraft:overworld positioned {x+.5} {y} {z+.5}"
        c.command(f'execute in minecraft:overworld run forceload add {x-2} {z-2} {x+2} {z+2}',ticket_pattern(x,z))
        def state(label, conditions):
            key=f'#{index}_{label}'
            c.write(f'scoreboard players set {key} oz_spawn_count 0')
            c.write('execute in minecraft:overworld '+conditions+
                    f' run scoreboard players set {key} oz_spawn_count 1')
            pattern=fr'{key} has [01] \[oz_spawn_count\]'.encode()
            c.command(f'scoreboard players get {key} oz_spawn_count',pattern)
            return b' has 1 ' in c.history[-1]
        loads=[]; physical=[]
        for a,b,d,material in proof['pins'][1:]:
            loads.append(f'if loaded {a} {b} {d}')
            physical.append(f'if block {a} {b-1} {d} minecraft:{material}')
            physical.extend(f'if block {a} {b+k} {d} minecraft:air' for k in range(3))
        ready_until=monotonic()+25
        while not state('loaded',' '.join(loads)):
            if monotonic()>=ready_until:raise ValueError(f'{key}: exact habitat chunks did not load')
            sleep(.2)
        failures=[predicate for i,predicate in enumerate(physical) if not state(f'cell{i}',predicate)]
        if failures:
            raise ValueError(f'{key}: actual floor/headroom differs: {failures}')
        def count(label,selector,expected):
            label=f'#{index}_{label}'
            c.write(f'scoreboard players set {label} oz_spawn_count 0')
            c.write(f'{spawn} store result score {label} oz_spawn_count if entity @e[{selector}]')
            c.command(f'scoreboard players get {label} oz_spawn_count',
                      fr'{label} has {expected} \[oz_spawn_count\]'.encode())
        near='type=cobblemon:pokemon,distance=..2'
        count('before',near,0)
        for t in ('item','experience_orb'):count('before_'+t,'type=minecraft:'+t+',distance=..12',0)
        root=cfg['root'].lower()
        wrong_kind=cfg.get('wrong')
        if wrong_kind is None:
            alt=next(s for k,s in sites.items() if key!=k)
            wrong_kind=alt['root'].lower(),alt['level']
        c.write(f'{spawn} run function {cfg["ns"]}:native_spawn {{species:"{root}"}}')
        count('total',near,1)
        def selector(species,level):
            return near+f',nbt={{Pokemon:{{Species:"cobblemon:{species}",Level:{level},PokemonData:["uncatchable"]}}}}'
        count('exact',selector(root,cfg['level']),1)
        count('wrong',selector(*wrong_kind) if cleanup is None else
              near+f',nbt={{Pokemon:{{Species:"cobblemon:{wrong_kind[0]}"}}}}',0)
        for t in ('item','experience_orb'):count('after_'+t,'type=minecraft:'+t+',distance=..12',0)
        result[key]=dict(species='cobblemon:'+root,level=cfg['level'],uncatchable=True,exact_entities=1,
                         wrong_species=0,prior_entities=0,items=0,experience_orbs=0,live_floors=9,live_clearance=27)
    if cleanup is not None:
        cleanup(c, sites)
    c.command('execute in minecraft:overworld run forceload remove all',
              rb'Unmarked all force loaded chunks in minecraft:overworld')
    c.command('execute in minecraft:overworld run forceload query',rb'No force loaded chunks were found in minecraft:overworld')
    c.command('list',zero)
    c.command('save-all flush',rb'Saved the game')
    return result


def run_beds(cache,java,prepare,sites, *, cleanup=None):
    with tempfile.TemporaryDirectory(prefix='origins-native-beds-') as t:
        root=Path(t); stage(cache,root)
        proofs,regions=prepare(root)
        (root/'eula.txt').write_text('eula=true\n')
        with subprocess.Popen([str(java),'-Xmx2048m','-jar','fabric-server.jar','nogui'],cwd=root,
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                              start_new_session=True) as proc:
            c=Console(proc)
            try:
                c.wait(rb'Done \([0-9.]+s\)!.*',110)
                result=inspect(c,proofs,sites,cleanup=cleanup)
                c.write('stop')
                c.wait(rb'ThreadedAnvilChunkStorage: All dimensions are saved',20)
                if proc.wait(timeout=20):raise ValueError('Native bed isolated server exit was not clean')
            except (ValueError, OSError, subprocess.SubprocessError) as failure:
                clean=False
                released=False
                if proc.poll() is None:
                    try:
                        c.write('execute in minecraft:overworld run forceload remove all')
                        c.command('execute in minecraft:overworld run forceload query',
                                  rb'No force loaded chunks were found in minecraft:overworld')
                        released=True
                    except (ValueError, OSError):
                        pass
                    try:
                        c.write('stop')
                        c.wait(rb'ThreadedAnvilChunkStorage: All dimensions are saved',20)
                        clean=proc.wait(timeout=20)==0
                    except (ValueError, OSError, subprocess.SubprocessError):
                        pass
                raise ValueError(f'{failure}\nFailure shutdown clean={clean}; tickets verified released={released}') from failure
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
    return result,regions


def run(cache,java,sealed,gust,packs):
    result,regions=run_beds(cache,java,lambda root:install(root,sealed,gust,packs),SITES)
    return dict(schema='origins/gustbreak-native-bed-command-no-player/1',beds=result, regions=regions,
                preserved_sealed_regions_except_gustbreak=True, sealed_sha256=SEALED, region_sha256=NATIVE,
                packs=PINS,zero_players=True,authenticated_client_verified=False,
                natural_spawning_verified=False,hunt_ai_battle_rewards_verified=False,
                online_mode=True,empty_whitelist=True,temporary_chunk_tickets_released=True,clean_stop=True,temporary_world_deleted=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('cache','java','sealed','gust','moss','basalt'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--accept-eula-for-this-fixture',action='store_true',required=True)
    a=p.parse_args()
    print(json.dumps(run(a.cache,a.java,a.sealed,a.gust,{'moss-lee':a.moss,'basalt-shoulder':a.basalt}),indent=2))


if __name__=='__main__':main()
