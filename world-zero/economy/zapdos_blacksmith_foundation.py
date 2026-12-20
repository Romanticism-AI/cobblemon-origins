"""OFF proposal: one paid local Blacksmith training order at the signed Zapdos Workshop."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
import json
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import workshop_paid_delivery as base

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sparse_harvest_runtime import PROFILE
from sparse_resource_binding import CASES
from profession_chains import canonical_pred

PIN='52e5c08c8d05143eb0f50f862f82952ba5ddc3cbf1133511344a2732c0df4421'
GRAPH='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'
CODE=351
SOURCE='training/zapdos_sluice_mold'
GATE='owzt_foundry'
PRACTICE='owrp_2_black'
COURT='@s[type=minecraft:player,gamemode=adventure,x=672.5,y=79,z=290.5,distance=..3,scores={owz_realm=2,owz_entry_safe=..0},nbt={OnGround:1b,DeathTime:0s}]'
OUTPUT='minecraft:brick[custom_data={origins_training:{recipe:"zapdos_sluice_mold",quality:1}},custom_name=\'{"text":"Sluice Casting Mold Q1"}\']'


def build(raw,graph_raw):
    need=base.need
    need(base.sha256(raw).hexdigest()==PIN and base.sha256(graph_raw).hexdigest()==GRAPH,
         'exact paid Workshop and canonical graph required')
    with ZipFile(BytesIO(raw)) as z:
        files={k:z.read(k).decode() for k in z.namelist()}
    need(not any(f'{CODE}' in line and 'owrp_input' in line for v in files.values() for line in v.splitlines())
         and not any(GATE in v or SOURCE in v for v in files.values()),'training trigger/identity collision')
    cf=PROFILE['zapdos']; realm,*_,clay_key,_=CASES['Lockbank-Freight']
    need(realm=='zapdos' and (clay_key,cf['model'],cf['tier'],cf['realm'],cf['item'])==
         ('lockbank_silt_clay',423250,1,2,'clay_ball'),'unreviewed Lockbank issuer')
    clay=f'minecraft:{cf["item"]}[custom_data~{{origins_sparse:{{source:"{clay_key}",realm:2,tier:1,quality:1}}}},custom_model_data=423250]'
    fiber=canonical_pred(json.loads(graph_raw),'stormfern_fiber',1)
    def path(k):return base.P+k+'.mcfunction'
    def extend(k,rows):files[path(k)]+='\n'.join(rows)+'\n'
    def write(k,rows):
        need(path(k) not in files,'derived profession path exists')
        files[path(k)]='\n'.join(rows)+'\n'
    def code(k):return f'function {base.N}:{k}'
    def say(v):return base.say(v)
    def refuse(v):return 'execute unless '+v+' run return 0'
    start=f'execute if score @s owrp_input matches {CODE} run '+code(SOURCE)
    player=files[path('player/zapdos')].splitlines()
    reset='scoreboard players set @s owrp_input 0'
    need(player.count(reset)==1 and player[1]=='execute if score @s owrp_input matches 1.. run '+code('request/fresh'),
         'stale-click handling changed')
    player.insert(player.index(reset),start)
    files[path('player/zapdos')]='\n'.join(player)+'\n'
    extend('load',[f'scoreboard objectives add {GATE} dummy',f'scoreboard players set #armed {GATE} 0'])
    menu=[{'text':'Blacksmith foundation: 1× Lockbank Silt Clay Q1 + 1× Stormfern Fiber Q1. '},
          {'text':'[Make mold once]','color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger owrp_input set {CODE}'}}]
    extend('menu/zapdos',[f'execute if score #armed {GATE} matches 1 if score @s {PRACTICE} matches 0 run tellraw @s '+json.dumps(menu)])
    inputs=(clay,fiber)
    out=[refuse(f'score #armed {GATE} matches 1'),refuse('score #armed owca_gate matches 1'),
         refuse('score #zapdos owrp_gate matches 1'),refuse('dimension minecraft:overworld'),
         refuse('entity '+COURT),'execute if entity @s[nbt={Health:0.0f}] run return 0',
         refuse('function '+base.N+':court/zapdos'),refuse(f'score @s owrp_input matches {CODE}'),
         f'scoreboard players set @s owrp_input 0',refuse(f'score @s {PRACTICE} matches 0'),
         f'scoreboard players reset @s {base.PAID}']
    for item in inputs:
        out += ['scoreboard players set @s owrp_count 0',
                f'execute store result score @s owrp_count run clear @s {item} 0',
                'execute unless score @s owrp_count matches 1.. run return run '+
                    say('Need exact Lockbank Silt Clay Q1 and Stormfern Fiber Q1. Nothing spent.')]
    out += ['execute unless function '+base.N+':conservation/select_slot run return run '+
            say('Make room for the Sluice Casting Mold. Nothing spent.')]
    for item in inputs:
        out += [f'scoreboard players set @s {base.DEBIT} 0',
                f'execute store result score @s {base.DEBIT} run clear @s {item} 1',
                'execute unless score @s '+base.DEBIT+' matches 1 run return run '+
                   say('Payment unconfirmed; no mold or practice issued.')]
    out += [f'scoreboard players set @s {base.PAID} {CODE}',code(SOURCE+'/deliver'),
            refuse('score @s owrp_ok matches 1'),
            f'scoreboard players set @s {PRACTICE} 1',
            say('Blacksmith foundation complete: 1 paid local practice. No global XP or currency awarded.')]
    write(SOURCE,out)
    write(SOURCE+'/deliver',[
        refuse(f'score @s {base.PAID} matches {CODE}'),f'scoreboard players reset @s {base.PAID}',
        'scoreboard players set @s owrp_ok 0',
        *(f'execute if score @s {base.SLOT} matches {i} unless items entity @s {slot} * '
          f'store success score @s owrp_ok run item replace entity @s {slot} with {OUTPUT} 1'
          for i,slot in enumerate(base.SLOTS,1)),
        f'scoreboard players reset @s {base.SLOT}'])
    files['origins-zapdos-blacksmith-foundation.json']=json.dumps(dict(
        schema='origins/zapdos-blacksmith-foundation/1',predecessor=PIN,graph=GRAPH,exactCosts=inputs,
        trigger=CODE,levelForOptionalClaySource=cf['level'],lockbankIssuerCurrentlySeparate=True,
        practiceObjective=PRACTICE,maxLocalPractice=1,artModel=None,gold=0,experience=0,requiredForLv10=False,
        outputsSellable=False,roleGateChanged=False,stage2RecipeActivation=False,active=False,
        cashout=False,crashAtomic=False),sort_keys=True)+'\n'
    return files


def bundle(raw,graph):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(build(raw,graph).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v.encode(),ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('paid-workshop','graph','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    raw=bundle(a.paid_workshop.read_bytes(),a.graph.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(base.sha256(raw).hexdigest())
