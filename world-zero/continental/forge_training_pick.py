"""Private forge follow-on: one optional training pick, no commercial Mining identity."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

NS='origins_private_forge_training'
GATE='owxmp_gate'
REQUEST='owxmp_pick'
SLOTS=tuple(f'{kind}.{i}' for kind,n in [('hotbar',9),('inventory',27)] for i in range(n))
PICK = """minecraft:stone_pickaxe[custom_model_data=423215,custom_data={origins_forge_training:{supervised:1b}},unbreakable={},custom_name='{"text":"Moraine Training Pick"}']"""
STATE=('owxmp_given','owxmp_slot','owxmp_seen','owxmp_age')
RECEIPT='origins_private_forge_shelf:attempt/verified_work'


def build():
    files={}
    def put(name,*data): files[name]='\n'.join(data)+'\n'
    def call(name): return f'function {NS}:{name}'
    def guard(test):return f'execute unless {test} run return 0'
    def say(note):return 'tellraw @s '+json.dumps({'text':note})
    def setv(k,v,a='@s'):return f'scoreboard players set {a} {k} {v}'
    put('load',f'scoreboard objectives add {REQUEST} trigger',
        *(f'scoreboard objectives add {o} dummy' for o in (GATE,*STATE)),
        setv(GATE,0,'#armed'),f'scoreboard players reset * {REQUEST}', 'scoreboard players reset * owxmp_seen')
    deps=[guard(f'score #armed {o} matches 1') for o in ('owca_gate','owpa_gate','owxmf_gate')]
    put('operator/arm',*deps,setv(GATE,1,'#armed'),'return 1')
    put('operator/disarm',setv(GATE,0,'#armed'),f'scoreboard players reset * {REQUEST}',
        'scoreboard players reset * owxmp_seen','return 1')
    put('eligible',guard(f'score #armed {GATE} matches 1'),*deps,
        guard('entity @s[type=minecraft:player,gamemode=adventure,tag=owze.issued,tag=owxt.issued,nbt={DeathTime:0s}]'),
        guard('score @s owze_id matches 1..'),guard('function '+RECEIPT),'return 1')
    put('tick','execute store result score #time owxmp_seen run time query gametime',
        f'execute if score #armed {GATE} matches 1 as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s '
        f'if {call("eligible")} run {call("desk")}',
        *(f'scoreboard players reset @a[scores={{{REQUEST}={span}}}] {REQUEST}' for span in ('1..','..-1')))
    put('desk',
        f'execute if score @s {REQUEST} matches 1 if score @s owxmp_seen matches 0.. run '+call('fresh'),
        'scoreboard players operation @s owxmp_seen = #time owxmp_seen',
        'execute if entity @s[tag=owxmp.issued] run return 0',
        'execute if score @s owxmp_given matches 1.. run return 0',
        f'scoreboard players enable @s {REQUEST}',
        'execute unless entity @s[tag=owxmp.hint] run '+say('Private training only: /trigger owxmp_pick to request one Moraine Training Pick. No Miner rank or commercial access.'),
        'tag @s add owxmp.hint')
    put('fresh','scoreboard players operation @s owxmp_age = #time owxmp_seen',
        'scoreboard players operation @s owxmp_age -= @s owxmp_seen',
        guard('score @s owxmp_age matches 0..1'),
        'return run '+call('request'))
    put('request',guard(f'function {NS}:eligible'),guard(f'score @s {REQUEST} matches 1'),
        'execute if entity @s[tag=owxmp.issued] run return 0',
        'execute if score @s owxmp_given matches 1.. run return 0',
        setv('owxmp_slot',0),
        *(f'execute if score @s owxmp_slot matches 0 unless items entity @s {slot} * '
          f'store success score @s owxmp_slot run item replace entity @s {slot} with {PICK} 1' for slot in SLOTS),
        'execute unless score @s owxmp_slot matches 1 run return run '+say('Clear one main inventory slot. No qualification or request entitlement was spent.'),
        # Both checks are account-local, and the whole transaction is synchronous.
        'scoreboard players operation @s owxmp_given = @s owze_id',
        'tag @s add owxmp.issued',
        say('Moraine Training Pick issued once for supervised trials. No Miner rank or production access.'))
    return files


def write(output):
    def add(z,k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    with ZipFile(output,'x') as z:
        add(z,'pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Moraine private training pick follow-on (OFF)'}}))
        for name in ('load','tick'):
            add(z,f'data/minecraft/tags/function/{name}.json',json.dumps({'values':[NS+':'+name]}))
        for name,data in sorted(build().items()):
            add(z,f'data/{NS}/function/{name}.mcfunction',data)
        add(z,'origins-forge-training-proof.json',json.dumps({'assessment_function':RECEIPT,
            'max_issued_per_profile':1,'vanilla_model':423215,'rank_granted':False,
            'commercial_tool_identity':False,'arm_on_load':False,'live_client_tested':False},sort_keys=True))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    write(a.output)
    print(sha256(a.output.read_bytes()).hexdigest())
