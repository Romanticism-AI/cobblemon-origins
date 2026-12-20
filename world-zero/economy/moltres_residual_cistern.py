"""Fresh review replacement for the current premium Cistern tool bottleneck."""
import argparse
import json
from pathlib import Path

import compose_v8_economy as c
from moltres_rivet_repair_reserve import WEAR, PICK, FITTING, GUARD
from stormfern_usable_repair_reserve import P, NS, bundle, js, need, read

PRE='fa8b618c854fe665104e791d729d7928245c5a6ab4e9ce61845eb93dfd29b74a'
ROOT='use/cistern_fitting/residual'
PRESERVED='origins-moltres-cistern-residual.json'
V=('owcr_before','owcr_after','owcr_due','owcr_ok')


def gate(predicate):return f'execute unless {predicate} run return 0'
def score(obj,value):return f'score @s {obj} matches {value}'
def say(text):return 'tellraw @s '+json.dumps({'text':text})


def build(source):
    original=read(source,PRE)
    proof=json.loads(original['Compatibility-Proof.json'])
    before=proof['members']
    need(c.manifest(original)==before,'exact ancestor pack inventory mismatch')
    def peer(key):
        n=c.NAMES[key]
        return original[c.REVIEW+n],before[n]
    w_raw,w_pin=peer('workshop');w=read(w_raw,w_pin)
    stock_raw,stock_pin=peer('blackglass');mine=read(stock_raw,stock_pin)
    reserve=json.loads(w[c.RIVET_INFO])
    need(reserve['blackglassSha256']==stock_pin,'predecessor reserve stock peer mismatch')
    for k in ('basalt_shoulder','calcite_rib','dry_fan'):
        file=mine[f'data/origins_canonical_blackglass/function/harvest/{k}.mcfunction']
        need(f'{WEAR} matches 3..12'.encode() in file and
             f'scoreboard players remove @s {WEAR} 3'.encode() in file,'authoritative harvest wear changed')
    a,b,d,ok=V
    need(all(x.encode() not in w[P+'load.mcfunction'] for x in V),'residual objective collision')
    w[P+'load.mcfunction']+=''.join(f'scoreboard objectives add {obj} dummy\n' for obj in V).encode()
    def put(key,*lines):
        full=P+key+'.mcfunction'
        need(full not in w,'new residual scope collision')
        w[full]=('\n'.join(lines)+'\n').encode()
    put(ROOT+'/eligible',
        gate('dimension minecraft:overworld'),
        gate('score #armed owca_gate matches 1'),
        gate('score #moltres owrp_gate matches 1'),
        gate('entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owrh.issued3,'
             'scores={owz_realm=3,owz_entry_safe=..0,owrh_id=1..,owrh_rank=1..},nbt={OnGround:1b,DeathTime:0s}]'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        gate('function origins_professions:court/moltres'),
        gate('function origins_canonical_class:eligible/starter_slot_1'),
        gate('items entity @s weapon.mainhand '+PICK),
        gate(score(WEAR,'1..2')),'return 1')
    for q in (2,3):
        item=FITTING[q]
        put(ROOT+f'/{q}',gate(f'function {NS}:{ROOT}/eligible'),
            f'scoreboard players set @s {a} -1',f'execute store result score @s {a} if items entity @s weapon.offhand {item}',gate(score(a,'1..64')),
            f'scoreboard players set @s {ok} 0',
            f'execute store success score @s {ok} run item modify entity @s weapon.offhand {NS}:consume_one',
            gate(score(ok,1)),f'scoreboard players set @s {b} -1',
            f'execute store result score @s {b} if items entity @s weapon.offhand {item}',
            f'scoreboard players operation @s {d} = @s {a}',f'scoreboard players remove @s {d} 1',
            gate(f'score @s {b} = @s {d}'),
            f'execute if {score(b,0)} if items entity @s weapon.offhand * run return 0',
            f'scoreboard players set @s {WEAR} 12',
            say(f'One Cistern Fitting Q{q} spent. Your remaining 1–2 uses were restored to 12.'))
        p=P+f'use/cistern_fitting/{q}.mcfunction'
        old=w[p].decode()
        rule=f'execute unless {score(WEAR,"0..0")} run return run '
        need(old.count(rule)==1 and item in old and f'players add @s {WEAR} 12' in old,
             'predecessor ordinary full repair mismatch')
        w[p]=old.replace(rule,
            f'execute if {score(WEAR,"1..2")} run return run function {NS}:{ROOT}/{q}\n'+rule).encode()
        hint=P+f'field/check/cistern_fitting/{q}.mcfunction'
        value=w[hint].decode()
        need(value.count(rule)==1 and f'[Use Cistern Fitting Q{q}]' in value,'predecessor exact quote mismatch')
        lines=value.splitlines()
        i=next(i for i,v in enumerate(lines) if v.startswith(rule))
        lines[i:i+1]=[
            f'execute if {score(WEAR,"1..2")} unless function {NS}:{ROOT}/eligible run return run '+say('Only the grounded Emberwell bench can resolve the last 1–2 uses.'),
            f'execute unless {score(WEAR,"0..2")} run return run '+say('Wait until fewer than three uses remain. Nothing spent.'),
        ]
        lines[-1]=lines[-1].replace('Restores 10/12/12 uses.','Restores to 12 from empty or from a 1–2-use remainder at Emberwell.')
        w[hint]=('\n'.join(lines)+'\n').encode()
    # Existing safety check can now consider an immediately usable Q2/Q3
    # at its exact grounded authority, without altering any payment command.
    reserve_key=P+GUARD.split(':',1)[1]+'.mcfunction'
    value=w[reserve_key].decode()
    last='execute if score @s owmr_count matches 1.. if score @s owrh_uses3 matches 0 run return 1'
    need(value.count(last)==2,'Rivet reserve qualifying stock path drift')
    w[reserve_key]=value.replace(last,last+f'\nexecute if score @s owmr_count matches 1.. if function {NS}:{ROOT}/eligible run return 1').encode()
    report={'schema':'origins/moltres-cistern-residual/1','active':False,
            'predecessorWorkshopSha256':w_pin,'blackglassSha256':stock_pin,
            'cooldownOrStockChanged':False,'oldFullRepairPreserved':True,
            'premiumQualities':[2,3],'residualUses':[1,2],'absoluteUsesAfter':12,
            'exactOneIngredientDeltaBeforeRepair':True,'conditionalRivetReserveAwareness':True,
            'noNewItemOrPracticeOrXp':True}
    w[PRESERVED]=js(report)
    raw=bundle(w); w_new=c.sha(raw)
    cook_raw,cook_pin=peer('cook');kit_raw,kit_pin=peer('kit')
    cook=c.rebind(cook_raw,cook_pin,[(k,f,w_pin,w_new) for k,f in c.COOK_INFOS])
    kit=c.rebind(kit_raw,kit_pin,[(c.KIT_INFO,'workshopPeerSha256',w_pin,w_new)])
    final=dict(original)
    for key,data in dict(workshop=raw,cook=cook,kit=kit).items():
        final[c.REVIEW+c.NAMES[key]]=data
    members=c.manifest(final)
    changed={n for n in members if members[n]!=before[n]}
    need(changed=={c.NAMES[k] for k in ('workshop','cook','kit')},'unrelated V8 member changed')
    new_proof={**proof,'predecessor':PRE,'members':members,'unchangedMembers':20,
               'schema':'origins/integrated-economy-cistern-residual-review/1',
               'peerShoreStillwingWorkshop':w_new,'nativeCombatVerified':False}
    final['Compatibility-Proof.json']=js(new_proof)
    final['README.txt']=b'OFF exact V8 economy successor: grounded residual Cistern grade correction only. No mount.\n'
    for key,rv,root in (('cook',cook,c.COOK_INFOS),('kit',kit,[(c.KIT_INFO,'workshopPeerSha256')])):
        data=read(rv,members[c.NAMES[key]])
        need(all(json.loads(data[name])[field]==w_new for name,field in root),'exact nested Workshop reference mismatch')
    return bundle(final)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args(); raw=build(a.source.read_bytes())
    with a.out.open('xb') as fp:fp.write(raw)
    print(c.sha(raw),a.out)


if __name__=='__main__':main()
