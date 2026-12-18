"""Private Hangingwater shelf and read-only Mining qualification verifier."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from freight_and_outwash import vox_walk
from hangingwater_cirque import BAYS,CONTACT,world
from moraine_approach import unpack

NS='origins_private_forge_shelf'
GATE='owxmf_gate'
SOURCE={'e':'eb5bf5ee58032797918e6c1284e1111cee9750caeb147858e36cf3f6bae6502e',
        'w':'659f02947efc7633c0e084c40960b2295d8fd9b3fc3c889d9a18c68fb7a1ebee'}
STAND=(-1677,117,-1654)
BENCH=(-1677,117,-1655)
FACES=(
    ('west',(-1681,117,-1656),(-1682,117,-1656),(-1680,117,-1656)),
    ('lee',(-1678,117,-1657),(-1679,117,-1657),(-1677,117,-1657)),
    ('upper',(-1671,118,-1654),(-1671,118,-1653),(-1671,118,-1655)),
)
COPPER='minecraft:copper_ore'
IRON='minecraft:iron_ore'
FURNACE='minecraft:blast_furnace'
MINIMUM_LEVEL=6
MINIMUM_SURVEY_STEP=3
# Each native observer-owned receipt stores the permanent identity of the
# unprivileged participant who completed the specific Tier-I sample face.
RECEIPTS=tuple('owxmf_'+row[0] for row in FACES)


def offset(p,dy): return (p[0],p[1]+dy,p[2])
def pos(p): return ' '.join(map(str,p))


def bind(fields):
    cells={}
    for side,digest in SOURCE.items():
        raw=(fields/f'hanging_cirque_{side}.json').read_bytes()
        if sha256(raw).hexdigest()!=digest:
            raise ValueError('Rehearsal must use the exact canonical Cirque sources')
        job=json.loads(raw)
        if job.get('job_id')!='hanging_cirque_'+side:
            raise ValueError('Wrong authored source')
        chunk=unpack(job)
        if set(cells)&set(chunk):
            raise ValueError('Duplicate canonical voxel')
        cells.update(chunk)
    if any(b in {'blast_furnace','iron_ore','deepslate_iron_ore'} for b in cells.values()):
        raise ValueError('Existing potential ore/forge should be re-surveyed first')
    added={BENCH:FURNACE}
    witnesses={}
    for key,stance,sample,seam in FACES:
        for h,b in ((sample,COPPER),(seam,IRON)):
            if sum(abs(x-y) for x,y in zip(stance,h))!=1 or h in added:
                raise ValueError('Face is not unique and adjacent')
            added[h]=b
    guards=set(added)|{STAND,*[feet for _,feet,_,_ in FACES]}
    for p in sorted(guards):
        floor=cells.get(offset(p,-1))
        if floor is None or any(offset(p,dy) in cells for dy in (0,1,2)):
            raise ValueError('Shelf support or swing clearance changed')
        witnesses[p]=floor
    joined={**cells,**{k:v.removeprefix('minecraft:') for k,v in added.items()}}
    start=world(CONTACT['Wash Mouth'][0])
    before=vox_walk(cells,start)
    after=vox_walk(joined,start)
    anchors=[world(x) for x in BAYS.values()]+[world(p) for p,_ in CONTACT.values()]
    if any(p not in after or before[p]!=after[p] for p in anchors):
        raise ValueError('Candidate changes an original Cirque landmark approach')
    for p in [STAND,*[row[1] for row in FACES]]:
        if p not in after or start not in vox_walk(joined,p):
            raise ValueError('Work stance is not bidirectionally reachable')
    return added,witnesses,{str(p):after[p] for p in [STAND,*[row[1] for row in FACES]]}


def qualifies(*,armed,adventure,realm,level,service,survey,exact_forge,class_eligible,profile,work_ids):
    return (armed and adventure and realm==1 and level>=MINIMUM_LEVEL and service==4 and
            survey>=MINIMUM_SURVEY_STEP and exact_forge and class_eligible and
            type(profile) is int and profile>0 and set(work_ids)==set(RECEIPTS) and
            all(type(n) is int and n==profile for n in work_ids.values()))


def compile_pack(geometry):
    added,floors,distances=geometry
    def guard(p):return 'execute unless '+p+' run return 0'
    def fn(k):return 'function '+NS+':'+k
    files={}
    def write(k,*value):files[f'data/{NS}/function/{k}.mcfunction']='\n'.join(value)+'\n'
    world_guard=guard('dimension minecraft:overworld')
    objectives=('owxmf_now','owxmf_owner','owxmf_hits','owxmf_at','owxmf_due')
    clear_markers='execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxmf.sample]'
    support=[f'if loaded {pos(p)} if block {pos(offset(p,-1))} minecraft:{b}' for p,b in floors.items()]
    head=[f'if block {pos(offset(p,d))} minecraft:air' for p in floors for d in (1,2)]
    clear=[f'if block {pos(p)} minecraft:air' for p in set(floors)-set(added)]
    shape=[guard(p.removeprefix('if ')) for p in [*support,*head,*sorted(clear)]]
    write('load',f'scoreboard objectives add {GATE} dummy',
          *(f'scoreboard objectives add {key} dummy' for key in (*RECEIPTS,*objectives)),
          f'scoreboard players set #armed {GATE} 0',clear_markers)
    write('shape',world_guard,*shape,*(guard(f'block {pos(p)} {b}') for p,b in added.items()),'return 1')
    write('operator/arm',world_guard,guard('score #armed owca_gate matches 1'),guard('score #armed owpa_gate matches 1'),
          guard(fn('shape')),f'scoreboard players set #armed {GATE} 1','return 1')
    write('operator/disarm',f'scoreboard players set #armed {GATE} 0',clear_markers)
    # Full preflight before the first placement; all targets are new air or
    # the already identical overlay. No implicit force-load or tick edits.
    write('operator/place',world_guard,'execute if entity @a run return 0',
          guard(f'score #armed {GATE} matches 0'),*shape,
          *(f'execute unless block {pos(p)} minecraft:air unless block {pos(p)} {b} run return 0' for p,b in added.items()),
          *(f'execute positioned {pos(p)} if entity @e[dx=0,dy=1,dz=0] run return 0' for p in added),
          *(f'execute if block {pos(p)} minecraft:air run setblock {pos(p)} {b} keep' for p,b in added.items()),
          f'return run {fn("shape")}')
    a,b,c=STAND
    write('attempt/base',world_guard,guard(f'score #armed {GATE} matches 1'),
          guard('score #armed owca_gate matches 1'),guard('score #armed owpa_gate matches 1'),
          guard('entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owze.issued,nbt={DeathTime:0s}]'),
          guard('score @s owze_id matches 1..'),
          guard('function origins_canonical_class:eligible/starter_slot_1'),
          guard('score @s owz_realm matches 1'),guard('score @s owxw_r1 matches 4'),
          guard(f'score @s owsuv_step matches {MINIMUM_SURVEY_STEP}..'),
          guard(f'score @s owzp_lv matches {MINIMUM_LEVEL}..'),'return 1')
    write('attempt/eligible',guard(fn('attempt/base')),
          guard(f'entity @s[x={a+.5},y={b},z={c+.5},distance=..0.80]'),guard(fn('shape')),'return 1')
    write('attempt/verified_work',guard(fn('attempt/eligible')),guard('score @s owze_id matches 1..'),
          *(guard(f'score @s {key} = @s owze_id') for key in RECEIPTS),'return 1')
    tick=[*(f'execute unless score #armed {gate} matches 1 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxmf.sample]'
            for gate in (GATE,'owca_gate','owpa_gate')),
          *(guard(f'score #armed {gate} matches 1') for gate in (GATE,'owca_gate','owpa_gate')),
          'execute store result score #now owxmf_now run time query gametime']
    for key,feet,sample,_ in FACES:
        x,y,z=feet
        sx,_,sz=sample
        at=(x+.5+.34*(sx-x),y,z+.5+.34*(sz-z))
        tag='owxmf.'+key
        marker=f'@e[type=minecraft:interaction,tag={tag},distance=..0.19,limit=1,sort=nearest]'
        set_scope=f'execute in minecraft:overworld positioned {pos(at)}'
        eligible=f'@a[gamemode=adventure,tag=owxt.issued,tag=owze.issued,distance=..12,scores={{owz_realm=1}}]'
        holder='#'+key
        tick.extend((
            f'{set_scope} unless {fn("shape")} run kill {marker}',
            f'{set_scope} if {fn("shape")} if entity {eligible} unless entity {marker} run summon minecraft:interaction ~ ~ ~ '
            + f'{{width:.52f,height:1.2f,response:1b,Tags:["owxmf.sample","{tag}"]}}',
            f'{set_scope} if {fn("shape")} as {marker} run {fn("work/read/"+key)}',
        ))
        write('work/release/'+key,*(f'scoreboard players set {holder} {field} 0'
             for field in ('owxmf_owner','owxmf_hits','owxmf_at','owxmf_due')))
        receipt='owxmf_'+key
        write('work/read/'+key,
              f'execute unless score {holder} owxmf_owner matches 0.. run {fn("work/release/"+key)}',
              f'execute if score {holder} owxmf_owner matches 1.. if score {holder} owxmf_due <= #now owxmf_now run {fn("work/release/"+key)}',
              f'execute if data entity @s attack on attacker if {fn("attempt/base")} '
              f'if entity @s[x={x+.5},y={y},z={z+.5},distance=..0.78] unless items entity @s weapon.mainhand * run {fn("work/hit/"+key)}',
              'execute if data entity @s attack run data remove entity @s attack')
        def notice(text): return 'tellraw @s '+json.dumps({'text':text})
        write('work/hit/'+key,guard(fn('attempt/base')),
              guard(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.78]'),
              f'execute if score @s {receipt} = @s owze_id run return run '+notice('This sample face is already witnessed.'),
              f'execute if score {holder} owxmf_owner matches 1.. unless score {holder} owxmf_owner = @s owze_id run return run '+notice('Another worker is sampling this face.'),
              f'execute if score {holder} owxmf_at > #now owxmf_now run return 0',
              f'execute unless score {holder} owxmf_hits matches 0..2 run return run {fn("work/release/"+key)}',
              f'scoreboard players operation {holder} owxmf_owner = @s owze_id',
              f'scoreboard players operation {holder} owxmf_at = #now owxmf_now',
              f'scoreboard players add {holder} owxmf_at 5',
              f'scoreboard players operation {holder} owxmf_due = #now owxmf_now',
              f'scoreboard players add {holder} owxmf_due 80',
              f'scoreboard players add {holder} owxmf_hits 1',
              f'execute if score {holder} owxmf_hits matches 3 run {fn("work/receipt/"+key)}')
        write('work/receipt/'+key,
              guard(f'score {holder} owxmf_hits matches 3'),guard(f'score {holder} owxmf_owner = @s owze_id'),
              f'execute if score @s {receipt} = @s owze_id run return 0',
              f'scoreboard players operation @s {receipt} = @s owze_id',
              fn('work/release/'+key),notice('Native sample work witnessed. No ore awarded.'))
        for f in ('load','operator/disarm'):
            files[f'data/{NS}/function/{f}.mcfunction']+=fn('work/release/'+key)+'\n'
    write('tick',*tick)
    files['data/minecraft/tags/function/tick.json']=json.dumps({'values':[NS+':tick']})
    files['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'Private forge shelf proof; no tools or rank (OFF)'}})
    files['data/minecraft/tags/function/load.json']=json.dumps({'values':[NS+':load']})
    files['origins-forge-shelf-source.json']=json.dumps({'source_sha256':SOURCE,'floor_materials':[(p,b) for p,b in floors.items()],
      'proposed_voxels':[(p,b) for p,b in added.items()],'reachable_steps':distances,'receipts_have_native_producer':True,
      'has_runtime_awards':False,'selected':False},sort_keys=True)
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for key,value in sorted(files.items()):
            z.writestr(ZipInfo(key,(2026,1,1,0,0,0)),value,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fields',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    data=compile_pack(bind(a.fields))
    with a.output.open('xb') as f:f.write(data)
    print(sha256(data).hexdigest())
