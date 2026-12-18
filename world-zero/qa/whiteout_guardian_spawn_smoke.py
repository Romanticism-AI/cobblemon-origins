"""Exact sealed nine-field, zero-player Whiteout proposed specimen smoke; default-OFF."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from run_alpha_onboarding_headless import Console
from run_private_five_fields_fabric import (ERR, PACK, READY, compare_after, closed_gate_matrix)
from run_private_nine_fields_fabric import inspect_stage, PIN as STAGE
from stage_private_nine_fields_fabric import GEO
from stage_private_five_fields_fabric import JAVA, WORLD, dump, exact, need, sha

sys.path.insert(0,str(Path(__file__).resolve().parent/'gameplay'))
from articuno_guardian_seats import SEAT_SHA

SEAT=SEAT_SHA['whiteout']
G=(-611,162,-2253)
REGION='region/r.-2.-5.mca'
FINAL_REGION='2f24620b5fe62a8dae1258286400a71e7cfe2a145ae8c93ef495fff030cc14a8'
NS='origins_whiteout_proposal'
PACK_NAME='ORIGINS-Whiteout-Guardian-Spawn-Proposal-OFF.zip'
SPECIES='sneasel'
WRONG='poliwag'
SAMPLE_LEVEL=10  # stock specimen sample, not accepted encounter or combat tuning
CENTER=(-610.5,162.0,-2252.5)
NEAR='type=cobblemon:pokemon,distance=..1.5'
AT='positioned '+' '.join(str(x) for x in CENTER)
STRICT=f'{NEAR},nbt={{Pokemon:{{Species:"cobblemon:{SPECIES}",Level:{SAMPLE_LEVEL},PokemonData:["uncatchable"]}}}}'
UUID=re.compile(r'has the following entity data: (\[I;\s?-?\d+, -?\d+, -?\d+, -?\d+\])')
POSITION_NBT="["+ ", ".join(f"{x:.1f}d" for x in CENTER)+"]"

def seat_input(path):
    return json.loads(exact(path,SEAT))

def make_macro(seat):
    need(seat['tier']==10 and tuple(seat['guardian'])==G and not seat['activation'],'wrong reviewed Whiteout seat')
    buildings=[]
    for a,b,c,m in seat['localWitnesses']:
        need(re.fullmatch(r'minecraft:[a-z_]+',m),'unsafe exact witness')
        buildings.append(f'if loaded {a} {b} {c} if block {a} {b} {c} {m}')
    guards='unless entity @a if score #armed owca_gate matches 0 if score #armed ocs_ctl matches 0 if score #room_whiteout ocs_ctl matches 0'
    body=(f'data modify storage {NS}:qa consent set value "sneasel"\n'+
        f'$execute in minecraft:overworld {AT} if data storage {NS}:qa {{consent:"$(exact_species)"}} '+
        guards+' '+' '.join(buildings)+' unless entity @e['+NEAR+
        '] unless entity @e[type=minecraft:item,distance=..12] unless entity @e[type=minecraft:experience_orb,distance=..12]'+
        f' run spawnpokemon sneasel level={SAMPLE_LEVEL} uncatchable\n'+
        f'execute in minecraft:overworld positioned {CENTER[0]} {CENTER[1]} {CENTER[2]} store success storage {NS}:qa matched byte 1 if entity @e[{STRICT},nbt={{Pos:{POSITION_NBT}}}]\n').encode()
    return body

def pack(seat):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for name,payload in {
            'pack.mcmeta':b'{"pack":{"pack_format":48,"description":"Private Whiteout stock specimen proposal only"}}\n',
            f'data/{NS}/function/native_spawn.mcfunction':make_macro(seat),
        }.items():
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),payload,compress_type=ZIP_DEFLATED)
    return out.getvalue()

def final_reader(stage,receipt):
    m=receipt['regionHashes']
    need(m.get(REGION)==FINAL_REGION,'wrong final Crown Perch region fingerprint')
    # Reuse official-format decoder, but adapt for an already exact staged directory:
    # produce no file and open only the exact existing Anvil member.
    from articuno_guardian_seats import decode,records,payload,chunk_key,AIR
    from functools import lru_cache
    @lru_cache(maxsize=16)
    def chunk(cx,cz):
        name=f'region/r.{cx//32}.{cz//32}.mca'
        if name!=REGION:return None
        table=records(exact(stage/WORLD/name,FINAL_REGION))
        packet=table.get(chunk_key(cx,cz))
        return decode(payload(packet),cx,cz) if packet else None
    def get(p):
        a,b,c=p
        data=chunk(a//16,c//16)
        return data.get((a%16,b,c%16),AIR) if data is not None else None
    return get

def preflight(stage,cache,seat_path):
    runtime=inspect_stage(stage,cache)
    seat=seat_input(seat_path)
    read=final_reader(stage,runtime)
    for x,y,z,m in seat['witnesses']:
        need(read((x,y,z))==m,f'final exact nine-field terrain differs at signed {(x,y,z)}')
    # Offline match compares only block identities. Do not call the entity-occupancy
    # verifier on fabricated zero entities; live verification independently follows.
    payload=pack(seat)
    return runtime,seat,payload,dict(schema='origins/whiteout-proposal-off-stage/1',
        sourceStage=STAGE,finalGeometry=GEO,finalRegion=FINAL_REGION,seat=SEAT,guardian=G,
        localBlocks=len(seat['localWitnesses']),checkedHistoricalBlocks=len(seat['witnesses']),
        packSha256=sha(payload),canonicalPacks=len(runtime['canonicalPacks']),species='cobblemon:'+SPECIES,
        specimenLevel=SAMPLE_LEVEL,specimenIsApproved=False,alphaMechanicProven=False,
        occupancyVerified=False,started=False,eulaAccepted=False,battle=False,reward=False)

def zero_players(c):
    c.send('list')
    c.wait(lambda s:bool(re.search(r'There are 0 of a max of \d+ players online',s)), 'private empty player list')
    c.assert_when('unless entity @a',label='actual loaded player absence')

def spawn_command(*,negative=False):
    # No caller-supplied species or level. Bind the one exact canonical proposal token.
    return f'execute in minecraft:overworld run function {NS}:native_spawn {{exact_species:"{WRONG if negative else SPECIES}"}}'

def confirm_unowned(c,scoped,entity):
    # Preserve the exact actor and every negative predicate. Read its UUID
    # as return witness; say would emit [Sneasel], not [Server], in this source.
    c.send(f'execute in minecraft:overworld {AT} as @e[{scoped},limit=1] '
           'unless data entity @s PokemonOwnerId unless data entity @s Pokemon.PokemonOriginalTrainer '
           'unless data entity @s BattleId '
           'unless entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"PLAYER"}}] '
           'unless entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"NPC"}}] '
           'run data get entity @s UUID')
    c.wait(lambda line: bool((m:=UUID.search(line)) and m[1]==entity),
           'exact native specimen UUID with no owner/trainer/battle fields')


def inspect_live(c,seat):
    gates=closed_gate_matrix(c)
    c.empty()
    need(not c.forced(),'unexpected initial operator ticket')
    chunks={(x//16,z//16) for x,_,z,_ in seat['localWitnesses']}
    need(1<=len(chunks)<=4,'unreviewed local preload footprint')
    targets={f'[{a}, {b}]' for a,b in chunks}
    entity=None
    loot_original=None
    try:
        for a,b in sorted(chunks):c.send(f'execute in minecraft:overworld run forceload add {a*16} {b*16}')
        need(c.forced()==chunks,'exact owned temporary ticket set')
        for (a,b) in sorted(chunks):
            local=[(x,y,z,m) for x,y,z,m in seat['localWitnesses'] if (x//16,z//16)==(a,b)]
            c.assert_when(' '.join(f'if loaded {x} {y} {z} if block {x} {y} {z} {m}' for x,y,z,m in local),
                          label='live signed room blocks',wait_for_chunk=True)
        c.empty()
        zero_players(c)
        for sel in ('type=minecraft:item','type=minecraft:experience_orb'):
            c.assert_when(f'{AT} unless entity @e[{sel},distance=..12]',label='zero original loot objects')
        c.send(spawn_command(negative=True))
        c.send(f'data get storage {NS}:qa matched')
        c.wait(lambda l:bool(re.search(r'has the following contents: 0b\s*$',l)), 'wrong proposed token cannot spawn')
        c.empty()
        c.send(spawn_command())
        c.send(f'data get storage {NS}:qa matched')
        c.wait(lambda l:bool(re.search(r'has the following contents: 1b\s*$',l)), 'same native macro exact spawn position witness')
        for key in ('matched','consent'):
            c.send(f'data remove storage {NS}:qa {key}')
            c.wait(lambda l:'Modified storage' in l,'ephemeral private witness removed')
        c.send(f'execute in minecraft:overworld {AT} run data get entity @e[{STRICT},limit=1] UUID')
        uid=c.wait(lambda l:bool(UUID.search(l)), 'fresh proposed entity native UUID')
        entity=UUID.search(uid)[1]
        scoped=f'{STRICT},nbt={{UUID:{entity}}}'
        for clauses,label in [
            (f'{AT} if entity @e[{scoped}]','exact Sneasel identity/type/level uncatchable'),
            (f'{AT} unless entity @e[{NEAR},nbt=!{{UUID:{entity}}}]','one specimen and no duplicate identity'),
            (f'{AT} unless entity @e[{NEAR},nbt={{Pokemon:{{Species:"cobblemon:{WRONG}"}}}}]','wrong species does not match'),
        ]:c.assert_when(clauses,label=label)
        confirm_unowned(c,scoped,entity)
        need(closed_gate_matrix(c)==gates,'gameplay authority changed')
        zero_players(c)
        c.send('gamerule doMobLoot')
        line=c.wait(lambda l:bool(re.search(r'Gamerule doMobLoot is currently set to: (true|false)',l)),'actual original loot gamerule')
        loot_original=re.search(r'set to: (true|false)',line)[1]
        if loot_original!='false':
            c.send('gamerule doMobLoot false')
            c.wait(lambda l:'Gamerule doMobLoot is now set to: false' in l,'no loot during exact disposal')
        c.send(f'execute in minecraft:overworld run kill @e[type=cobblemon:pokemon,nbt={{UUID:{entity}}}]')
        c.wait(lambda l:'Killed ' in l,'dispose only exact native specimen')
        c.assert_when('unless entity @e[type=cobblemon:pokemon] unless entity @e[type=minecraft:item] unless entity @e[type=minecraft:experience_orb]',
                      label='verified zero specimen, loot or XP after disposal',wait_for_chunk=True)
    finally:
        if loot_original=='true':
            c.send('gamerule doMobLoot true')
            c.wait(lambda l:'Gamerule doMobLoot is now set to: true' in l,'restored original private gamerule')
        # Every ticket belongs to this rehearsal. Remove only our exact acquired set.
        for a,b in sorted(c.forced() & chunks):
            c.send(f'execute in minecraft:overworld run forceload remove {a*16} {b*16}')
        need(not c.forced(),'fixture leaked an operator ticket')
    zero_players(c)
    need(closed_gate_matrix(c)==gates,'gate changed after cleanup')
    return dict(position=list(CENTER),priorSpecimens=0,exactSpecimens=1,wrongSpecies=0,
        nativeOwnerFieldsAbsent=True,uncatchable=True,wrongSpawnTokenDenied=True,battling=False,localBlockChecks=len(seat['localWitnesses']),
        outputItems=0,outputXPOrbs=0,cleanupVerified=True,closedGates=len(gates),temporaryTicketsReleased=True)

def run(stage,cache,seat_path,java,log):
    exact(java,JAVA)
    runtime,seat,payload,meta=preflight(stage,cache,seat_path)
    need(not log.exists() and not log.is_symlink(),'new private log only')
    with TemporaryDirectory(prefix='origins-whiteout-proposal-') as temp:
        root=Path(temp)/'fixture'
        shutil.copytree(stage,root)
        need(inspect_stage(root,cache)==runtime,'fresh source copy differs')
        extra=root/WORLD/'datapacks'/PACK_NAME
        with extra.open('xb') as f:f.write(payload)
        with socket.socket() as s:
            s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        prop=root/'server.properties'
        prop.write_text(prop.read_text().replace('server-port=25565\n',f'server-port={port}\n')+'difficulty=peaceful\n')
        (root/'eula.txt').write_text('eula=true\n')
        proc=subprocess.Popen([java,'-Xms512m','-Xmx2800m','-jar','fabric-server.jar','nogui'],cwd=root,
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',bufsize=1)
        c=Console(proc)
        try:
            c.wait(lambda l:READY.search(l),'exact sealed Fabric startup',150)
            need(any('Loading Minecraft 1.21.1 with Fabric Loader 0.20.1' in l for l in c.lines)
                 and any('- cobblemon 1.8.4' in l for l in c.lines),'exact native versions not observed')
            c.send('datapack list enabled')
            l=c.wait(lambda l:'enabled:' in l and '[vanilla' in l,'exact private pack list')
            active=PACK.findall(l)
            need(len(active)==19 and set(active)==set(runtime['canonicalPacks'])|{PACK_NAME}
                 and '[cobblemon (Fabric mod)]' in l,'unexpected active pack/registry')
            result=inspect_live(c,seat)
            c.send('stop')
            c.wait(lambda l:'All dimensions are saved' in l,'all-dimension shutdown save',65)
            need(proc.wait(timeout=10)==0,'nonzero private server exit')
            c.reader.join(timeout=3)
            need(not any('joined the game' in l or ERR.search(l) for l in c.lines),'unauthorized client or native pack parse failure')
            exact(extra,meta['packSha256']);extra.unlink()
            invariant=compare_after(root,runtime,port)
        finally:
            if proc.poll() is None:
                try:
                    c.send('stop');proc.wait(timeout=30)
                except (OSError,ValueError,subprocess.TimeoutExpired):
                    if proc.poll() is None:proc.kill();proc.wait(timeout=10)
            c.reader.join(timeout=3)
            with log.open('x') as f:f.writelines(c.lines)
    need(inspect_stage(stage,cache)==runtime,'original sealed stage changed')
    return dict(meta,started=True,eulaAccepted=True,occupancyVerified=True,result=result,
                **invariant,cleanStop=True,zeroPlayers=True,authenticatedLogin=False,temporaryWorldDeleted=True)

def main():
    p=ArgumentParser(description=__doc__)
    for key in ('stage','cache','seat','report'):p.add_argument('--'+key,type=Path,required=True)
    for key in ('java','log','macro-pack'):p.add_argument('--'+key,type=Path)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument('--preflight-only',action='store_true')
    modes.add_argument('--accept-eula-for-this-fixture',action='store_true')
    a=p.parse_args()
    need(not a.report.exists() and not a.report.is_symlink(),'fresh report required')
    if a.preflight_only:
        _,_,payload,result=preflight(a.stage,a.cache,a.seat)
        if a.macro_pack:
            with a.macro_pack.open('xb') as f:f.write(payload)
    else:
        need(a.java and a.log and not a.macro_pack,'scoped native run needs exact Java and fresh log only')
        result=run(a.stage,a.cache,a.seat,a.java,a.log)
    with a.report.open('xb') as f:f.write(dump(result))
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':main()
