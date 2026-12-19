"""One exact, OFF private non-signature Buckler for an actual paid Moltres profile."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from canonical_arrival import inputs
from profession_chains import BASE, canonical_pred

NS='origins_private_cistern_buckler'
G='owcb_gate'
TRIGGER='owcb_order'
TAG='owcb.issued'
MODEL=423279
SHIELD=f'minecraft:shield[custom_model_data={MODEL},custom_data={{origins_equipment:{{key:"cistern_buckler",realm:3,tier:1,signature:0b}}}}]'
NAME=json.dumps({'text':'Cistern Buckler','italic':False},separators=(',',':'))
RESULT=SHIELD[:-1]+f",custom_name='{NAME}']"
PICK='minecraft:wooden_pickaxe[custom_model_data=423232,custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
SLOTS=tuple(f'{group}.{i}' for group,n in (('hotbar',9),('inventory',27)) for i in range(n))
WORKSHOP='264116552cdc3b458d3d8ec79adeab479295bf2794eb204c5c951fe9db1b97fd'

def build(court, *, player_offer=False):
    files={}
    def put(k,*lines):files[k]='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def need(c):return 'execute unless '+c+' run return 0'
    def say(s):return 'tellraw @s '+json.dumps({'text':s})
    assert court['code']==3 and tuple(court['anchor'])==(-896,104,673) and len(court['pad'])==9
    x,y,z=court['anchor']
    raw=BASE.read_bytes()
    if sha256(raw).hexdigest()!='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6':
        raise ValueError('Review exact Blackglass Copper and Q1 repair recipe identities')
    copper={q:canonical_pred(json.loads(raw),'blackglass_copper',q) for q in (1,2,3)}
    gates=(need('score #armed owca_gate matches 1'),need('score #armed owpa_gate matches 1'),
           need('score #moltres owrp_gate matches 1'),need('score #armed owxt_gate matches 1'))
    put('load',*(f'scoreboard objectives add owcb_{k} dummy' for k in ('gate','qty','tmp','grade','slot','paid')),
        f'scoreboard objectives add {TRIGGER} trigger',f'scoreboard players set #armed {G} 0',
        f'scoreboard players reset * {TRIGGER}')
    put('operator/arm',*gates,f'scoreboard players set #armed {G} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {G} 0',f'scoreboard players reset * {TRIGGER}','return 1')
    put('eligible',need(f'score #armed {G} matches 1'),*gates,need('dimension minecraft:overworld'),
        need('entity @s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s},tag=owxt.issued,tag=owrh.issued3,scores={owz_realm=3,owzp_lv=3..,owxw_r3=4,owz_entry_safe=0,owrh_uses3=0..12,owrp_3_black=1..}]'),
        need(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..1.25]'),
        need('function origins_canonical_class:eligible/starter_slot_1'),
        need('function origins_professions:court/moltres'),
        *((need('entity @s[nbt={OnGround:1b},scores={owpa_home=3,owzp_lv=3..10,owrh_id=1..}]'),) if player_offer else ()),
        'return 1')
    put('tick',need(f'score #armed {G} matches 1'),
        f'execute as @a[scores={{{TRIGGER}=1}}] at @s if function {NS}:eligible run '+call('order'),
        *((f'execute as @a[scores={{{TRIGGER}=2}}] at @s if function {NS}:eligible run '+call('offer'),) if player_offer else ()),
        f'scoreboard players reset @a[scores={{{TRIGGER}=..-1}}] {TRIGGER}',
        f'scoreboard players reset @a[scores={{{TRIGGER}=1..}}] {TRIGGER}',
        f'execute as @a at @s if function {NS}:eligible run scoreboard players enable @s {TRIGGER}',
        *((f'execute as @a[tag=!owcb.offer_hint,tag=!{TAG}] at @s if function {NS}:eligible run '+call('offer/hint'),)
          if player_offer else ()))
    count=['scoreboard players set @s owcb_qty 0','scoreboard players set @s owcb_grade 0']
    for q,match in copper.items():
        count.extend(('scoreboard players set @s owcb_tmp 0',
                      f'execute store result score @s owcb_tmp run clear @s {match} 0',
                      'scoreboard players operation @s owcb_qty += @s owcb_tmp',
                      f'execute if score @s owcb_grade matches 0 if score @s owcb_tmp matches 1.. run scoreboard players set @s owcb_grade {q}'))
    put('order',need(call('eligible')),
        f'execute if entity @s[tag={TAG}] run return run '+say('A Cistern Buckler was already made for this profile.'),
        need(f'items entity @s weapon.mainhand {PICK}'),*count,
        'execute unless score @s owcb_qty matches 4.. run return run '+say('Need four genuine Copper: one for the buckler, three reserved for repair. Nothing spent.'),
        'scoreboard players set @s owcb_slot 0',
        *(f'execute if score @s owcb_slot matches 0 unless items entity @s {slot} * run '+call(f'place/{i}')
          for i,slot in enumerate(SLOTS,1)),
        'execute unless score @s owcb_slot matches 1..36 run return run '+say('Open a normal inventory slot. Nothing spent.'),
        'scoreboard players set @s owcb_paid 0',
        *(f'execute if score @s owcb_grade matches {q} store result score @s owcb_paid run clear @s {match} 1'
          for q,match in copper.items()),
        'execute unless score @s owcb_paid matches 1 run return run '+call('rollback'),
        f'tag @s add {TAG}',say('Cistern Buckler forged. Equip it in your offhand.'),'return 1')
    if player_offer:
        # One read-only eligibility routine shared by the quote and the debit path.
        # Denials explicitly return zero: tellraw itself has a successful result.
        scan=tuple(f'execute if score @s owcb_slot matches 0 unless items entity @s {slot} * '
                   f'run scoreboard players set @s owcb_slot {i}' for i,slot in enumerate(SLOTS,1))
        checks=(
            (f'if entity @s[tag={TAG}]','issued','A Cistern Buckler was already made for this profile.'),
            (f'unless items entity @s weapon.mainhand {PICK}','tool','Hold your Ashford Pick to place the order. Nothing spent.'),
            ('unless score @s owcb_qty matches 4..','stock','Need four genuine Copper: one for the buckler, three reserved for repair. Nothing spent.'),
            ('unless score @s owcb_slot matches 1..36','capacity','Open a normal inventory slot. Nothing spent.'),
        )
        rejected=[]
        for predicate,key,message in checks:
            path=f'offer/refuse/{key}'
            put(path,say(message),'return 0')
            rejected.append(f'execute {predicate} run return run '+call(path))
        put('offer/check',need(call('eligible')),*rejected[:2],*count,
            rejected[2],'scoreboard players set @s owcb_slot 0',*scan,rejected[3],'return 1')
        hint=json.dumps([{'text':'Emberwell Blacksmith · '},
                          {'text':'[View Cistern Buckler]','color':'gold','underlined':True,
                           'clickEvent':{'action':'run_command','value':f'/trigger {TRIGGER} set 2'}}])
        put('offer/hint',need(call('eligible')),f'tellraw @s {hint}','tag @s add owcb.offer_hint')
        button=json.dumps([{'text':'Cistern Buckler · 1 Blackglass Copper; keep 3 for pick repair. '},
                          {'text':'[Forge]','color':'gold','underlined':True,
                           'clickEvent':{'action':'run_command','value':f'/trigger {TRIGGER} set 1'}}])
        put('offer',need(call('offer/check')),'tellraw @s '+button,'return 1')
        original=files['order'].splitlines()
        start=original.index('scoreboard players set @s owcb_slot 0')
        put('order',need(call('offer/check')),
            'scoreboard players set @s owcb_tmp 0',*original[start:])
    for i,slot in enumerate(SLOTS,1):
        put(f'place/{i}',f'execute unless items entity @s {slot} * store success score @s owcb_tmp run item replace entity @s {slot} with {RESULT} 1',
            f'execute if score @s owcb_tmp matches 1 run scoreboard players set @s owcb_slot {i}')
    put('rollback',*(f'execute if score @s owcb_slot matches {i} if items entity @s {slot} {SHIELD} run item replace entity @s {slot} with minecraft:air'
                     for i,slot in enumerate(SLOTS,1)),say('Payment did not complete. Buckler not issued.'),'return 0')
    return files

def write(out,landmarks,neutral,workshop,*,player_offer=False):
    if sha256(workshop.read_bytes()).hexdigest()!=WORKSHOP:raise ValueError('Expected exact reserve Workshop pack')
    realms,_=inputs(landmarks,neutral)
    write_functions(out,build(realms['moltres'],player_offer=player_offer))


def write_functions(out,files):
    with ZipFile(out,'x') as z:
        def put(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        put('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS private Cistern Buckler (OFF)'}}))
        for key in ('load','tick'):put('data/minecraft/tags/function/'+key+'.json',json.dumps({'values':[NS+':'+key]}))
        for k,v in sorted(files.items()):put(f'data/{NS}/function/{k}.mcfunction',v)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('output','landmarks','neutral','workshop'):p.add_argument(arg,type=Path)
    p.add_argument('--player-offer',action='store_true',help='Optional in-court equipment preview (OFF on load)')
    a=p.parse_args();write(a.output,a.landmarks,a.neutral,a.workshop,player_offer=a.player_offer)
