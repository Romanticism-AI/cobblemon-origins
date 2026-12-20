"""Exact OFF supervised Articuno smelt settlement and paid global Blacksmith XP."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from crafting_profession_levels import CURVE, G as GLOBAL_GATE, GAIN
from frostiron_recovery_order import NS, FUNC, GATE as TRAINING_GATE
from frostiron_training import stock
from forge_training_pick import SLOTS

RECOVERY='ea7d4a59dacced590b1986d425e0877d08bfbfe56d500026d87378c6be6cbeb4'
WORKSHOP='d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5'
G='owxfb_gate'; SELECT='owxfb_slot'; FIRST='owxfb_first'
WEIGHT=6


def need(condition,message):
    if not condition:raise ValueError(message)


def guard(x):
    return f'execute unless {x} run return 0'


def call(path):
    return f'function {NS}:{path}'


def say(message):
    return 'tellraw @s '+json.dumps({'text':message},ensure_ascii=False)


def read(raw,pin):
    need(sha256(raw).hexdigest()==pin,'exact OFF source required')
    with ZipFile(BytesIO(raw)) as z:
        need(len(set(z.namelist()))==len(z.namelist()),'duplicate archive member')
        return {key:z.read(key) for key in z.namelist()}


def build(training_raw,workshop_raw):
    files=read(training_raw,RECOVERY)
    cmp=read(workshop_raw,WORKSHOP)
    name='data/origins_professions/function/craft_profession/commit/black.mcfunction'
    expected=f'scoreboard players operation @s owcpx_black_xp += @s {GAIN}'
    need(expected.encode() in cmp[name] and f'owcpx_black_xp {CURVE[-1]}'.encode() in cmp[name]
         and bytes(f'scoreboard players set #armed {GLOBAL_GATE} 0','ascii') in
             cmp['data/origins_professions/function/load.mcfunction'],'global Blacksmith XP ABI changed')
    def put(k,lines,replace=False):
        path=FUNC+k+'.mcfunction'
        need((path in files)==replace,'training function collision or missing path')
        files[path]=('\n'.join(lines)+'\n').encode()
    def append(k,lines):
        files[FUNC+k+'.mcfunction']+=('\n'.join(lines)+'\n').encode()
    old=files[FUNC+'bench/smelt.mcfunction'].decode().splitlines()
    need(len([x for x in old if 'bench/place/' in x])==36 and
         len([x for x in old if 'owxfi_paid run clear @s ' in x and x.endswith(' 2')])==1 and
         len([x for x in old if 'bench/rollback' in x])==1,'supervised smelt source changed')
    append('load',[f'scoreboard objectives add {o} dummy' for o in (G,SELECT,FIRST)]+[
        f'scoreboard players set #armed {G} 0',f'scoreboard players reset * {SELECT}'])
    put('blacksmith_xp/arm',[
        guard('dimension minecraft:overworld'),guard(f'score #armed {TRAINING_GATE} matches 1'),
        guard(f'score #armed {GLOBAL_GATE} matches 1'),f'scoreboard players set #armed {G} 1','return 1'])
    put('blacksmith_xp/disarm',[f'scoreboard players set #armed {G} 0',
        f'scoreboard players reset * {SELECT}','return 1'])
    def setv(k,v):return f'scoreboard players set @s {k} {v}'
    put('bench/smelt',[
        guard(call('bench/eligible')),guard('score @s owxfi_first = @s owze_id'),
        setv('owxfi_count',0),setv('owxfi_paid',0),setv('owxfi_placed',0),setv('owxfi_slot',0),setv(SELECT,0),
        f'$execute store result score @s owxfi_count run clear @s {stock("ore")} 0',
        'execute unless score @s owxfi_count matches 2.. run return run '+say('Need two own authentic Q1 training Ore.'),
        *(f'execute if score @s {SELECT} matches 0 unless items entity @s {slot} * run '+setv(SELECT,i)
          for i,slot in enumerate(SLOTS,1)),
        f'execute unless score @s {SELECT} matches 1..36 run return run '+say('Clear one main inventory slot. No Ore was spent.'),
        f'$execute store result score @s owxfi_paid run clear @s {stock("ore")} 2',
        'execute unless score @s owxfi_paid matches 2 run return run '+say('Exact payment unconfirmed; no Ingot or XP issued.'),
        *(f'$execute if score @s {SELECT} matches {i} run {call(f"bench/place/{i}")} {{owner:$(owner)}}'
          for i in range(1,37)),
        'execute unless score @s owxfi_placed matches 1 run return run '+say('Paid slot unconfirmed. No re-issue, refund or XP was attempted.'),
        f'execute unless score @s owxfi_slot = @s {SELECT} run return 0',
        call('blacksmith_xp/award'),
        say('Two own Q1 training Ore became one Q1 Frostiron Ingot · Training.'),
        'execute if score @s owxfi_uses matches 0..5 run '+say('Keep this Ingot for maintenance. Fewer than two fresh Ore can be mined on this budget.'),
    ],replace=True)
    put('blacksmith_xp/award',[
        guard('score @s owxfi_paid matches 2'),guard('score @s owxfi_placed matches 1'),
        guard(f'score @s {SELECT} matches 1..36'),guard(f'score @s owxfi_slot = @s {SELECT}'),
        setv('owxfi_paid',0),setv('owxfi_placed',0),setv(SELECT,0),setv('owxfi_slot',0),
        guard(f'score #armed {G} matches 1'),guard(f'score #armed {GLOBAL_GATE} matches 1'),
        guard(call('bench/eligible')),guard('score @s owxfi_first = @s owze_id'),
        f'scoreboard players add @s {FIRST} 0',guard(f'score @s {FIRST} matches 0..1'),
        'scoreboard players add @s owcpx_black_xp 0',guard(f'score @s owcpx_black_xp matches 0..{CURVE[-1]}'),
        setv(GAIN,WEIGHT),f'execute if score @s {FIRST} matches 0 run scoreboard players add @s {GAIN} {WEIGHT}',
        setv(FIRST,1),'return run function origins_professions:craft_profession/commit/black'])
    # Legacy provisional rollback had active branches which are unused after this paid-first change.
    # Remove these from the alternative, retaining historical archive byte-for-byte externally.
    for key in tuple(files):
        if key.startswith(FUNC+'bench/undo/') or key==FUNC+'bench/rollback.mcfunction':
            del files[key]
    files['origins-frostiron-paid-blacksmith-xp.json']=json.dumps({
        'schema':'origins/frostiron-paid-blacksmith-xp/1','requiresExactRecoverySha256':RECOVERY,
        'requiresExactWorkshopSha256':WORKSHOP,'xpPerPaidSmelt':WEIGHT,'firstBonus':WEIGHT,'curve':CURVE,
        'paidBeforeConcreteSlotInsert':True,'globalBlacksmithOnly':True,'localPracticeChanged':False,
        'characterRankChanged':False,'noCommercialToolAuthority':True,'noAutoRefund':True,
        'noCrashAtomicityClaim':True,'armedOnLoad':False,'nativePlayed':False,
    },sort_keys=True,separators=(',',':')).encode()+b'\n'
    out=BytesIO()
    with ZipFile(out,'w') as pack:
        for key,v in sorted(files.items()):
            pack.writestr(ZipInfo(key,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('recovery','workshop','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    body=build(a.recovery.read_bytes(),a.workshop.read_bytes())
    with a.out.open('xb') as f:f.write(body)
    print(sha256(body).hexdigest())


if __name__=='__main__':
    main()
