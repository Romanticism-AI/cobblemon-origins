"""One exact OFF replacement of the supervised Frostiron pack, not a new unlock."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from frostiron_training import GATE, INPUT, NS, USES, WASTE, stock
from canonical_frostpine import TIMBER as TIMBER_STACK

PIN = 'bba08d0befcfff7ab53fd2bb4dca42c7da9a6030a8404c77f2c61653a898cfc4'
RECEIPT = '965bdc95d686b572ec4c4103a91b746fec6191125e127d846655e218bf93d1c3'
FUNC = f'data/{NS}/function/'
G = 'owxfr_gate'
DONE = 'owxfr_done'
CHECK, TOTAL, DEBIT = 'owxfr_check', 'owxfr_total', 'owxfr_paid'
COST, TIMBER_RESERVE, RESTORE = 2, 2, 2 * WASTE
TIMBER = {q:f'minecraft:stick[custom_model_data=423211,custom_data={{stillwing:{{timber:1b,quality:{q}}}}}]'
          for q in (1,2,3)}


def eligible(*, armed, trained, at_forge, own_pick, used, wear, timber, ore, ingots):
    """Reference policy on exact current carried stock after authoritative predicates."""
    if any(v is not True for v in (armed,trained,at_forge,own_pick)) or used is not False:
        return False
    if (type(timber) is not tuple or len(timber)!=3
            or any(type(x) is not int or x<0 for x in (*timber,wear,ore,ingots))):
        return False
    return (wear < WASTE and wear+RESTORE <= USES and ingots == 0 and ore < 2
            and timber[1]>=COST and sum(timber)>=COST+TIMBER_RESERVE)


def _private_functions():
    def call(k):return f'function {NS}:{k}'
    def say(msg):return 'tellraw @s '+json.dumps({'text':msg})
    def count(obj,item):return f'execute store result score @s {obj} run clear @s {item} 0'
    def guard(test):return f'execute unless {test} run return 0'
    return {
      'recovery/operator/arm': [
          guard('dimension minecraft:overworld'), guard(f'score #armed {GATE} matches 1'),
          guard('function origins_private_forge_shelf:shape'),
          f'scoreboard players set #armed {G} 1','return 1'],
      'recovery/operator/disarm':[f'scoreboard players set #armed {G} 0','return 1'],
      'recovery/try': [
          guard(f'score #armed {G} matches 1'), guard(call('bench/eligible')),
          guard('score @s owxfi_first = @s owze_id'),
          f'execute if score @s {DONE} matches 1.. run return run '+say('This one-time recovery order has been used.'),
          'execute unless score @s owxfi_uses matches 0..2 run return run '+say('This order is for a stalled pick: zero to two uses.'),
          '$'+count(CHECK,stock('ingot')),
          f'execute unless score @s {CHECK} matches 0 run return run '+say('Use your own training Ingot at this forge instead.'),
          '$'+count(CHECK,stock('ore')),
          f'execute unless score @s {CHECK} matches 0..1 run return run '+say('Forge your two own training Ore, then use that Ingot.'),
          count(CHECK,TIMBER[2]),
          f'execute unless score @s {CHECK} matches {COST}.. run return run '+say('Bring two genuine Q2 Frostpine Timber.'),
          f'scoreboard players operation @s {TOTAL} = @s {CHECK}',
          *(line for q in (1,3) for line in (
              count(CHECK,TIMBER[q]), f'scoreboard players operation @s {TOTAL} += @s {CHECK}')),
          f'execute unless score @s {TOTAL} matches {COST+TIMBER_RESERVE}.. run return run '+
          say('Keep two verified Frostpine Timber (any grade) for your axe kit, after payment.'),
          f'scoreboard players set @s {DEBIT} 0',
          f'execute store result score @s {DEBIT} run clear @s {TIMBER[2]} {COST}',
          # Normally unreachable on the game thread: exact precheck and exact same-item
          # debit are contiguous commands; defensively restore only a reported partial debit.
          f'execute if score @s {DEBIT} matches 1 run give @s {TIMBER_STACK[2]} 1',
          guard(f'score @s {DEBIT} matches {COST}'),
          f'scoreboard players operation @s {DONE} = @s owze_id',
          f'scoreboard players add @s owxfi_uses {RESTORE}',
          say('Recovery paid: two Q2 Timber spent, six supervised uses restored. Keep the next Ingot for maintenance.'),
          'return 1'],
    }


def emit(raw):
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('requires the exact native-proved supervised Frostiron pack')
    with ZipFile(BytesIO(raw)) as original:
        files = {k:original.read(k) for k in original.namelist()}

    def insert(k,before,line):
        member = FUNC+k+'.mcfunction'
        text = files[member].decode()
        if text.count(before)!=1:raise ValueError('changed exact source command')
        files[member] = text.replace(before,line+'\n'+before).encode()

    def replace(k,old,new):
        member=FUNC+k+'.mcfunction'; body=files[member].decode()
        if body.count(old)!=1:raise ValueError('changed exact source command')
        files[member]=body.replace(old,new).encode()

    insert('load',f'scoreboard objectives add {INPUT} trigger','\n'.join([
        *(f'scoreboard objectives add {k} dummy' for k in (G,DONE,CHECK,TOTAL,DEBIT)),
        f'scoreboard players set #armed {G} 0']))
    replace('bench/desk',f'score @s {INPUT} matches 1..2',f'score @s {INPUT} matches 1..3')
    repair = f'execute if score @s {INPUT} matches 2 run function {NS}:bench/repair with storage {NS}:transaction item'
    recovery = f'execute if score @s {INPUT} matches 3 run function {NS}:recovery/try with storage {NS}:transaction item'
    replace('bench/choose', repair, repair+'\n'+recovery)
    member=FUNC+'bench/desk.mcfunction'
    # Preserve original 1/2 menu and completion; show a separate explicit order only while armed.
    files[member] += (f'execute if score #armed {G} matches 1 unless entity @s[tag=owxfr.intro] run tellraw @s '+
        json.dumps({'text':'Stalled pick? /trigger owxfi_order set 3 · 2 genuine Q2 Timber, keep 2 Timber for your axe. Once only.'})+
        f'\nexecute if score #armed {G} matches 1 run tag @s add owxfr.intro\n').encode()
    for k,v in _private_functions().items():files[FUNC+k+'.mcfunction']=('\n'.join(v)+'\n').encode()
    files['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'Private Frostiron recovery order (OFF replacement)'}}).encode()
    files['origins-frostiron-recovery.json']=json.dumps(
        {'replaces_exact_sha256':PIN,'original_native_receipt_sha256':RECEIPT,'auto_arm':False,
         'new_gear':False,'grants_rank':False,'commercial_unlock':False,'proof':'offline-only'},sort_keys=True).encode()
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('exact_original',type=Path); p.add_argument('output',type=Path)
    a=p.parse_args()
    data=emit(a.exact_original.read_bytes())
    with a.output.open('xb') as f:f.write(data)
    print(sha256(data).hexdigest())
