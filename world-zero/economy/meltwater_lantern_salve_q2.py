"""Optional earned Q2 companion stage for the exact OFF Meltwater Salve."""
import argparse
import json
from pathlib import Path

from compose_v8_economy import NAMES, REVIEW, sha
import meltwater_lantern_salve as m
from stormfern_usable_repair_reserve import bundle, js, need, read

SOURCE='700f1d386ef8d321af3bd47e338f860db018c92bbbb04a489e7144804cb51ae3'
INTEGRATED='fa8b618c854fe665104e791d729d7928245c5a6ab4e9ce61845eb93dfd29b74a'
LEDGER='owml_q1_paid'
XP=9
DURATION=28
PROOF='origins-meltwater-lantern-salve.json'
LO='origins-meltwater-lantern-salve-q2.json'


def build(salve, integrated):
    old=read(salve,SOURCE)
    peers=read(integrated,INTEGRATED)
    manifest=json.loads(peers['Compatibility-Proof.json'])
    def dep(name):
        member=NAMES.get(name,'ORIGINS-Canonical-Frostpine-OFF.zip')
        return read(peers[REVIEW+member],manifest['members'][member])
    workshop=dep('workshop');cook=dep('cook');forest=dep('frostpine')
    needed=f'data/{m.SHORE_NS}/function/'
    need(m.STOCK.encode() in cook[needed+'cook/order.mcfunction']
         and all(m.STOCK.encode() in cook[needed+f'harvest/{edge}.mcfunction'] or
                 ('origins_seed:{key:"river_pith",quality:1}').encode() in cook[needed+f'harvest/{edge}.mcfunction']
                 for edge in ('south','west')),
         'exact River Pith source or Cook use changed')
    need(m.MATERIAL[2].encode() in forest['data/origins_canonical_frostpine/function/deliver/2.mcfunction'],
         'exact Frostpine Q2 source changed')
    need(b'owcpx_alch_xp += @s owcpx_gain' in workshop['data/origins_professions/function/craft_profession/commit/alch.mcfunction'],
         'exact shared Alchemist commit changed')
    old_meta=json.loads(old[PROOF])
    need((old_meta['shoreSha256'],old_meta['frostpineSha256'],old_meta['workshopSha256'])==(m.SHORE,m.FROSTPINE,m.WORKSHOP),
         'original Salve dependency identity changed')
    # All code stays supplied by the exact review input; advance only three
    # original peer references after supplying final, exact integrated bytes.
    old_meta['shoreSha256']=manifest['members'][NAMES['cook']]
    old_meta['workshopSha256']=manifest['members'][NAMES['workshop']]
    need(old_meta['frostpineSha256']==manifest['members']['ORIGINS-Canonical-Frostpine-OFF.zip'],
         'Frostpine peer did not remain byte exact')
    old[PROOF]=js(old_meta)
    def get(name):return old[m.P+name+'.mcfunction'].decode()
    def put(name,body):old[m.P+name+'.mcfunction']=body.encode()
    def replace(text,source,goal,times=1):
        need(text.count(source)==times,'exact Salve path position changed: '+source)
        return text.replace(source,goal)
    need(LEDGER not in get('load'),'Q1 proof storage collision')
    put('load',get('load')+f'scoreboard objectives add {LEDGER} dummy\n')
    clean_paid=get('paid')
    local='scoreboard players add @s '+m.PRACTICE+' 0'
    # Count only genuine delivered paid Q1; no XP gate requirement to
    # establish witnessed local practice, and no reset on reload.
    put('paid',replace(clean_paid,local,f'scoreboard players add @s {LEDGER} 0\n'
        f'execute if score @s {LEDGER} matches 0..1 run scoreboard players add @s {LEDGER} 1\n'+local))
    stage_gate=f'execute unless score @s {LEDGER} matches 2 run return run '+m.say(
        'Prepare two paid Q1 Lantern Salves first. Nothing spent.')
    order=get('craft')
    order=replace(order,f'score @s {m.INPUT} matches 1 run return 0',f'score @s {m.INPUT} matches 3 run return 0')
    consume=f'scoreboard players set @s {m.INPUT} 0\n'
    order=replace(order,consume,consume+stage_gate+'\n')
    order=replace(order,'Bring three genuine Q1 Pith; two stay for Cook.','Bring four genuine Q1 Pith; two stay for Cook.')
    order=replace(order,f'score @s {m.COUNT} matches 3.. run return run '+m.say('Bring four genuine Q1 Pith; two stay for Cook.'),
                         f'score @s {m.COUNT} matches 4.. run return run '+m.say('Bring four genuine Q1 Pith; two stay for Cook.'))
    order=replace(order,f'run clear @s {m.STOCK} 1\n',f'run clear @s {m.STOCK} 2\n')
    raw_test='Exact payment unconfirmed: no salve or XP issued.'
    partial=m.reject(f'score @s {m.COUNT} matches 1',raw_test)
    check=order.index(f'run clear @s {m.STOCK} 2\n')
    direct=order.index(partial,check)
    order=order[:direct]+order[direct:].replace(partial,m.reject(f'score @s {m.COUNT} matches 2',raw_test),1)
    # The total-stock loop includes each grade exactly once. Swap grade 1
    # and grade 2 predicates only in that scope, so Q2 is never counted twice.
    order=replace(order,m.count(m.TIMBER[1]),m.count(m.TIMBER[2]),1)
    reservation=m.count(m.TIMBER[2])+'\n'+f'scoreboard players operation @s {m.TOTAL} += @s {m.COUNT}'
    order=replace(order,reservation,m.count(m.TIMBER[1])+'\n'+f'scoreboard players operation @s {m.TOTAL} += @s {m.COUNT}')
    order=replace(order,f'run clear @s {m.TIMBER[1]} 1\n',f'run clear @s {m.TIMBER[2]} 1\n')
    order=replace(order,'Bring genuine Q1 Timber for the binder.','Bring genuine Q2 Timber for the binder.')
    order=replace(order,m.call('deliver'),m.call('q2/deliver'))
    order=replace(order,m.call('paid'),m.call('q2/paid'))
    order=replace(order,'Meltwater Lantern Salve prepared.','Meltwater Lantern Salve Q2 prepared.')
    put('q2/craft',order)
    put('q2/deliver',replace(get('deliver'),m.SALVE,m.SALVE.replace('quality:1','quality:2').replace(' Q1',' Q2'),36))
    # Q2 uses the same local cap, global cap, and shared first-recipe
    # objective, but earns no extra first bonus for a different grade.
    payment=replace(clean_paid,f'scoreboard players set @s {m.GAIN} 6',f'scoreboard players set @s {m.GAIN} {XP}')
    payment=replace(payment,f'execute if score @s {m.FIRST} matches 0 run scoreboard players add @s {m.GAIN} 6\n','')
    put('q2/paid',payment)
    use=replace(get('apply'),f'score @s {m.INPUT} matches 2 run return 0',f'score @s {m.INPUT} matches 4 run return 0')
    use=replace(use,m.TRIM,m.TRIM.replace('quality:1','quality:2'))
    use=replace(use,f'minecraft:night_vision {m.DURATION} 0',f'minecraft:night_vision {DURATION} 0')
    use=replace(use,'Meltwater Lantern Salve applied.','Meltwater Lantern Salve Q2 applied.')
    put('q2/apply',use)
    tick=get('tick')
    reset=f'scoreboard players reset * {m.INPUT}\n'
    rows=''.join(f'execute if score #armed {m.G} matches 1 as @a[scores={{{m.INPUT}={n}}}] at @s run '+m.call(name)+'\n'
                 for n,name in ((3,'q2/craft'),(4,'q2/apply')))
    put('tick',replace(tick,reset,rows+reset))
    for site,num,text in (('bench',3,'Q2: two Pith + one Q2 Timber after two paid Q1s.'),
                          ('bank',4,'Q2: 28 seconds of Night Vision at this bank.')):
        end=f'tag @s add owml.{site}\n'
        info=[{'text':text+' '},{'text':'[Prepare Q2]' if num==3 else '[Apply Q2]',
            'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {m.INPUT} set {num}'}}]
        put('offer/'+site,replace(get('offer/'+site),end,
            f'execute unless entity @s[tag=owml.{site}] run tellraw @s '+json.dumps(info)+'\n'+end))
    old[LO]=js({'schema':'origins/meltwater-lantern-salve-q2/1','active':False,
       'predecessorSha256':SOURCE,'integratedPeerSha256':INTEGRATED,'prerequisitePaidQ1':2,
       'protectedQ1Pith':2,'protectedAnyTimber':2,'costQ1Pith':2,'costQ2Timber':1,
       'nightVisionSeconds':DURATION,'sameCooldown':True,'sameSlotAndPaidBoundary':True,'paidXp':XP,
       'distinctFirstBonus':False,'newStock':False,'newRawCarrier':False})
    return bundle(old)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('salve','economy','out'):p.add_argument(k,type=Path)
    a=p.parse_args();data=build(a.salve.read_bytes(),a.economy.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    print(sha(data),a.out)


if __name__=='__main__':main()
