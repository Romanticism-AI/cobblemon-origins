"""Off-by-default court / hunt-margin route, ending in a real local repair."""
import argparse
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from canonical_arrival import REALMS, inputs
from profession_chains import CONSUME_ONE
from sparse_world import DRY, bounded_read, parse_job, parse_masks, strict
from starter_work_orders import SCOPE, STOCK

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'continental'))
sys.path.insert(0,str(ROOT/'wildlife'))
from continental_hunt import SEEDS, MASK, read, read_habitat_proof

NS='origins_canonical_contract'
INPUT='owxw_contract'
GATE='owxw_gate'
DEBIT='owxw_debit'
RESTORE='owxw_restore'
AFTER='owxw_after'
PARTS={1:STOCK[1],2:'Stormfern Wrap (Q1–Q3)',3:'Cistern Fitting (Q1–Q3)'}
APPROACH={'articuno':'stillwing-moraine','zapdos':'stormlee-reedglass','moltres':'emberwell-cinderline'}
SEAM={'articuno':'Moraine-Seam-Sparse-Job.json','zapdos':'Lockbank-Freight-Sparse-Job.json','moltres':'Redwash-Quarry-Sparse-Job.json'}


def dry_steps(blocks,start,end):
    def stand(x,y,z):
        return (blocks.get((x,y-1,z)) in DRY and not
                ((x,y,z) in blocks or (x,y+1,z) in blocks))
    if not stand(*start) or not stand(*end):
        return None
    seen={start}
    todo=deque([(start,0)])
    while todo:
        here,cost=todo.popleft()
        if here==end:
            return cost
        x,y,z=here
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            u,v=x+dx,z+dz
            for h in (y,y+1,y-1):
                point=u,h,v
                if point in seen or not stand(*point):
                    continue
                if (h>y and (x,y+2,z) in blocks) or (h<y and (u,y+1,v) in blocks):
                    continue
                seen.add(point)
                todo.append((point,cost+1))
    return None


def bind(root):
    continent,macro,landmarks,hunts,neutral=(root/n for n in ('continent','macro','landmarks','hunts','neutral'))
    masks_raw=bounded_read(continent/'Continental-Masks.json.gz')
    if sha256(masks_raw).hexdigest()!=MASK:
        raise ValueError('Canonical reservation mask differs')
    masks=parse_masks(strict(masks_raw))
    courts,_=inputs(landmarks,neutral)
    out={}
    for folder,proofname,key,realm,job,*_,ph,jh,zh in SEEDS:
        proof,proof_hash=read_habitat_proof(hunts/proofname,key,realm,ph)
        home=tuple(courts[realm]['anchor'])
        if realm=='articuno':
            mouth=tuple(proof['previous_contact'])
            field=tuple(proof['rear'])
        elif realm=='zapdos':
            mouth=tuple(proof['entry_outer'])
            field=tuple(proof['retreat'])
        else:
            mouth=tuple(proof['retreat_check']['source_join_feet'][0])
            field=tuple(proof['quiet_ledge'])
        packpath=hunts/folder/'ORIGINS-Sparse-Terrain-Job.zip'
        read(packpath,zh)
        huntbuf=read(hunts/(folder+'-Sparse-Job.json'),jh)
        courtfile=landmarks/REALMS[realm][2]
        sources=[courtfile,continent/SEAM[realm],*sorted((macro/APPROACH[realm]).glob('*.json'))]
        blocks={}; owner={}; digests={}
        for p,raw in [(p,bounded_read(p)) for p in sources]+[(hunts/(folder+'-Sparse-Job.json'),huntbuf)]:
            doc=strict(raw)
            if doc.get('schema')!='origins.world-zero.sparse-job.v1':
                continue
            ident,chunks=parse_job(doc,MASK,masks)
            digests[str(p.relative_to(root))]=sha256(raw).hexdigest()
            if p==courtfile and digests[str(p.relative_to(root))]!=courts[realm]['source_sha256']:
                raise ValueError('Court proof changed')
            for c in chunks:
                if c.realm!=realm:
                    raise ValueError('Mixed realm route job')
                for (x,y,z),block in c.cells.items():
                    pos=(c.cx*16+x,y,c.cz*16+z)
                    if pos in blocks:
                        raise ValueError('Overwritten route terrain')
                    blocks[pos]=block.removeprefix('minecraft:')
                    owner[pos]=ident
        def floor(p):
            x,y,z=p
            return x,y-1,z
        if owner.get(floor(home))!=REALMS[realm][3] or owner.get(floor(field))!=job or owner.get(floor(mouth)) in (None,job,REALMS[realm][3]):
            raise ValueError(f'Checkpoint does not belong to the court, approach and hunt jobs: {realm}')
        distances=[]
        for a,b in ((home,mouth),(mouth,field),(field,home)):
            steps=dry_steps(blocks,a,b)
            if steps is None or steps<5:
                raise ValueError(f'Missing separated dry waypoint: {realm}, {a} to {b}')
            distances.append(steps)
        out[realm]={'points':[home,mouth,field],'floors':[blocks[floor(p)] for p in (home,mouth,field)],
                    'jobs':[owner[floor(p)] for p in (home,mouth,field)],'habitat':folder.replace('-',' '),
                    'geometry_sha256':digests,'hunt_proof_sha256':proof_hash,'dry_graph_steps':distances}
    return out


# Opt-in canonical onboarding uses only the first three units on the existing
# [0,1,3,6,...,45] curve. No generic XP receiver or client-provided amount.
BOOTSTRAP_GATE='owxw_xp_gate'
BOOTSTRAP_LEDGER='owxw_xp_step'
BOOTSTRAP_LEVELS=((1,2),(2,2),(2,3))


def build(sites=None):
    f={}
    def put(key,*lines):f[key]='\n'.join(lines)+'\n'
    def call(key):return f'function {NS}:{key}'
    def say(text):return 'tellraw @s '+json.dumps({'text':text})
    def button(text,i):
        return 'tellraw @s '+json.dumps({'text':text,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {i}'}})
    def need(cond,message):return f'execute unless {cond} run return run '+say(message)
    put('load',f'scoreboard objectives add {INPUT} trigger',f'scoreboard objectives add {GATE} dummy',
        *(f'scoreboard objectives add {obj} dummy' for obj in (DEBIT,RESTORE,AFTER)),
        *(f'scoreboard objectives add owxw_r{r} dummy' for r in (1,2,3)),
        *(f'scoreboard players set #{realm} {GATE} 0' for realm in SCOPE),
        *((
            f'scoreboard objectives add {BOOTSTRAP_GATE} dummy',
            f'scoreboard objectives add {BOOTSTRAP_LEDGER} dummy',
            f'scoreboard players set #onboard {BOOTSTRAP_GATE} 0',
        ) if sites else ()))
    if not sites:
        put('tick','return 0')
        return f
    put('operator/arm_onboarding',
        'execute unless score #armed owca_gate matches 1 run return 0',
        'execute unless score #armed owpa_gate matches 1 run return 0',
        f'scoreboard players set #onboard {BOOTSTRAP_GATE} 1','return 1')
    put('operator/disarm_onboarding',f'scoreboard players set #onboard {BOOTSTRAP_GATE} 0','return 1')
    tick=[]
    for realm,site in sites.items():
        r,_,_,_,_,cargo,tool,wear,gain=SCOPE[realm]
        model={1:423212,2:423241,3:423244}[r]
        tool_model={1:423210,2:423230,3:423232}[r]
        cargo=f'minecraft:{cargo[:-1]},custom_model_data={model}]'
        tool=f'minecraft:{tool[:-1]},custom_model_data={tool_model}]'
        state=f'owxw_r{r}'
        issued='owze.issued' if r==1 else f'owrh.issued{r}'
        home=REALMS[realm][1]
        name=site['habitat']
        _,mouth,field=site['points']
        def route_pos(p):return f'({p[0]}, {p[1]}, {p[2]})'
        def near(i):
            x,y,z=site['points'][i]
            return (f'if entity @s[x={x+.5},y={y},z={z+.5},distance=..0.9] if loaded {x} {y} {z} '
                    f'if block {x} {y-1} {z} minecraft:{site["floors"][i]} '
                    f'if block {x} {y} {z} minecraft:air if block {x} {y+1} {z} minecraft:air')
        for step,(old_level,new_level) in enumerate(BOOTSTRAP_LEVELS,1):
            stance=(1,2,0)[step-1]
            # A cancelled/restarted route does not reset the persistent ledger.
            expected_points=old_level-1  # No existing talent node unlocks before 2.
            # The level-2 talent may already have been spent; preserve its point ledger.
            common=[
                f'execute unless score #onboard {BOOTSTRAP_GATE} matches 1 run return 0',
                'execute unless score #armed owca_gate matches 1 run return 0',
                'execute unless score #armed owpa_gate matches 1 run return 0',
                f'execute unless score #{realm} {GATE} matches 1 run return 0',
                'execute unless dimension minecraft:overworld run return 0',
                f'execute unless entity @s[type=minecraft:player,gamemode=adventure,nbt={{DeathTime:0s}},scores={{owz_realm={r},owz_entry_safe=..0}}] run return 0',
                f'execute unless score @s owpa_home matches {r} run return 0',
                'execute unless score @s owzp_class matches 1..6 run return 0',
                f'execute unless function {NS}:onboarding/footing/{realm}/{step} run return 0',
            ]
            put(f'onboarding/footing/{realm}/{step}',f'execute {near(stance)} run return 1','return 0')
            # A newly bound profile may not yet have its first ledger score.
            # Reject a negative or nonzero existing score without creating one.
            ordinal=(f'execute if score @s {BOOTSTRAP_LEDGER} = @s {BOOTSTRAP_LEDGER} '
                     f'unless score @s {BOOTSTRAP_LEDGER} matches 0 run return 0' if step==1 else
                     f'execute unless score @s {BOOTSTRAP_LEDGER} matches {step-1} run return 0')
            profile=(ordinal,
                     f'execute unless score @s owzp_xp matches {step-1} run return 0',
                     f'execute unless score @s owzp_lv matches {old_level} run return 0',
                     f'execute unless score @s owzp_pt matches 0..{expected_points} run return 0')
            put(f'onboarding/eligible/{realm}/{step}',*profile,'return 1')
            # Preflight before advancing the route or spending a part. Rewinding
            # an unpaid circuit does not make already-earned steps payable again.
            replay=([f'execute if score @s {BOOTSTRAP_LEDGER} matches {step}..2 run return 1']
                    if step<3 else [])
            put(f'onboarding/ready/{realm}/{step}',
                f'execute unless score #onboard {BOOTSTRAP_GATE} matches 1 run return 1',
                *common,f'execute unless score @s {state} matches {step} run return 0',
                *replay,f'return run function {NS}:onboarding/eligible/{realm}/{step}')
            paid=[f'execute unless score @s {DEBIT} matches 1 run return 0'] if step==3 else []
            put(f'onboarding/{realm}/{step}',*common,
                f'execute unless score @s {state} matches {step+1} run return 0',*paid,
                f'execute unless function {NS}:onboarding/eligible/{realm}/{step} run return 0',
                f'scoreboard players set @s {BOOTSTRAP_LEDGER} {step}',
                f'scoreboard players set @s owzp_xp {step}',
                *((f'scoreboard players set @s owzp_lv {new_level}',
                   'scoreboard players add @s owzp_pt 1') if new_level!=old_level else ()),
                say(f'Onboarding milestone confirmed: +1 XP · Level {new_level}.'),
                'return 1')
        tick.append(f'execute if score #armed owca_gate matches 1 if score #{realm} {GATE} matches 1 '
                    f'as @a[gamemode=adventure,scores={{owz_realm={r}}}] at @s if dimension minecraft:overworld run '+call('player/'+realm))
        # Native lethal movement can zero Health before DeathTime advances.
        # Stop at player dispatch, before irreversible route, XP or payment changes.
        put('player/'+realm,'execute if entity @s[nbt={Health:0.0f}] run return 0',
            f'scoreboard players add @s {state} 0',f'scoreboard players enable @s {INPUT}',
            f'execute if score @s {INPUT} matches 1 run '+call('menu/'+realm),
            f'execute if score @s {INPUT} matches 2 if score @s {state} matches 0 {near(0)} run '+call('start/'+realm),
            f'execute if score @s {state} matches 1 {near(1)} run '+call('mouth/'+realm),
            f'execute if score @s {state} matches 2 {near(2)} run '+call('field/'+realm),
            f'execute if score @s {INPUT} matches 3 if score @s {state} matches 3 {near(0)} run '+call('finish/'+realm),
            f'execute if score @s {INPUT} matches 9 if score @s {state} matches 1..3 {near(0)} run '+call('cancel/'+realm))
        put('menu/'+realm,say(f'{home}: first service circuit to the known {name} margin and back.'),
            say(f'Return with one {PARTS[r]} in your offhand and your issued tool in your main hand. No battle is required.'),
            *(f'execute if score @s {state} matches {i} run '+say(note) for i,note in enumerate(('Available at your sanctuary.',f'Find the hunt approach at {route_pos(mouth)}.',f'Visit the surveyed hunt margin at {route_pos(field)}.','Return to your sanctuary for service.','Your first service circuit is already complete.'))),
            f'execute if score @s {state} matches 0 {near(0)} run '+button('[Accept]',2),
            f'execute if score @s {state} matches 3 {near(0)} run '+button('[Apply materials]',3),
            f'execute if score @s {state} matches 1..3 {near(0)} run '+button('[Cancel circuit]',9))
        put('start/'+realm,f'scoreboard players set @s {state} 1',say(f'Follow the road to {name}. Bring a workshop part back.'))
        put('mouth/'+realm,f'execute unless function {NS}:onboarding/ready/{realm}/1 run return 0',f'scoreboard players set @s {state} 2',call('onboarding/'+realm+'/1'),say(f'{name} approach logged. Travel to the surveyed margin.'))
        put('field/'+realm,f'execute unless function {NS}:onboarding/ready/{realm}/2 run return 0',f'scoreboard players set @s {state} 3',call('onboarding/'+realm+'/2'),say(f'{name} margin recorded. Return to {home}; no mobs need to be fought.'))
        put('cancel/'+realm,f'scoreboard players set @s {state} 0',say('Unfinished circuit canceled; no materials moved.'))
        # The paid milestone cannot award XP while sanctuary protection is live.
        # Deny before clearing a part or advancing the irreversible route state.
        guards=[need('score @s owz_entry_safe matches ..0','Wait for sanctuary protection to expire, then apply your repair part again. Nothing consumed.'),
                need(f'function {NS}:onboarding/ready/{realm}/3','Your next onboarding milestone is not ready. Check the route and try again. Nothing consumed.'),
                need(f'entity @s[tag={issued}]','Use your already-issued local tool.'),
                need(f'items entity @s weapon.mainhand {tool}','Hold the matching local tool.'),
                f'scoreboard players set @s {RESTORE} 0']
        if r==1:
            guards.extend(['execute if items entity @s weapon.offhand minecraft:paper[custom_data~{stillwing:{kit:1b,fine:1b}}] run return run '+say('Keep your Fine Kit. This circuit uses the basic repair kit only.'),
                           f'execute if items entity @s weapon.offhand {cargo} run scoreboard players set @s {RESTORE} {gain}'])
        else:
            # Match the existing workshop tiers and cap; no alternate ID or made-up grade.
            for q in (1,2,3):
                graded=cargo.replace('quality:1',f'quality:{q}')
                restore=min(12,gain+2*(q-1))
                guards.append(f'execute if items entity @s weapon.offhand {graded} run scoreboard players set @s {RESTORE} {restore}')
        put('finish/'+realm,*guards,
            need(f'score @s {RESTORE} matches 8..12',f'Hold one genuine {PARTS[r]} in your offhand.'),
            need(f'score @s {wear} matches 0..12','The local tool wear could not be verified. Nothing consumed.'),
            f'scoreboard players operation @s {AFTER} = @s {wear}',
            f'scoreboard players operation @s {AFTER} += @s {RESTORE}',
            need(f'score @s {AFTER} matches 0..12','Wait until the part can restore its full value. Nothing consumed.'),
            f'scoreboard players set @s {DEBIT} 0',
            f'execute store success score @s {DEBIT} run item modify entity @s weapon.offhand {NS}:consume_one',
            need(f'score @s {DEBIT} matches 1','No part was debited.'),
            f'scoreboard players operation @s {wear} = @s {AFTER}',
            f'scoreboard players set @s {state} 4',call('onboarding/'+realm+'/3'),say('First service complete. The actual worn tool was maintained; nothing else issued.'))
    put('tick',*tick,*(f'scoreboard players set @a[scores={{{INPUT}={test}}}] {INPUT} 0' for test in ('..-1','1..')))
    return f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--evidence-root',type=Path)
    a=p.parse_args()
    sites=bind(a.evidence_root) if a.evidence_root else None
    with ZipFile(a.output,'w') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Canonical first service contracts (off)'}}))
        for tag in ('load','tick'):
            write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for name,lines in sorted(build(sites).items()):
            write(f'data/{NS}/function/{name}.mcfunction',lines)
        if sites:
            write(f'data/{NS}/item_modifier/consume_one.json',json.dumps(CONSUME_ONE))
            write('origins-canonical-first-contract-evidence.json',json.dumps(sites,sort_keys=True))


if __name__=='__main__':
    main()
