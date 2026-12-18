"""Optional, private, observation-only Articuno waterworks investigation."""
from argparse import ArgumentParser
from fractions import Fraction
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import read_region
from outwash_starter_habitats import voxels_between
from slagveil_private_habitat import pin
from ten_field_coverage import distances, exact_graph
from whiteout_calcite_lee import HOME, TERRAIN, ANCHOR
from wildlife_bridge import export

NS='origins_articuno_waterworks'
SLATE='7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e'
KETTLE='b7bf709e22f0323e7d03a7f8aed18362f05cc45f17beea6330d7e1831b60992f'
# Original Slatewake, NOT the optional later Driftglass architecture alternate.
SITES=(
    ('Driftglass Watch','region/r.-4.-2.mca',(-1838,116,-842),(-1838,124,-842),'stripped_spruce_log',
     'The overhead beam marks the sheltered reference. Read the exposed calcite at Kettlecut Reach to compare where runoff was measured.'),
    ('Runoff Gauge','region/r.-4.-3.mca',(-1924,93,-1378),(-1923,94,-1378),'calcite',
     'The calcite scale sits above the dry channel, not in the roadway. Compare it with the exposed copper rail at Iceglass Relay.'),
    ('Iceglass Relay','region/r.-3.-4.mca',(-1430,125,-1870),(-1431,126,-1869),'copper_block',
     'Survey complete: sheltered timber, low calcite scale, high copper datum. Whiteout Roost access is unchanged.'),
)
TTL=24000


def survey(terrain,slate,kettle):
    for p,h in ((terrain,TERRAIN),(slate,SLATE),(kettle,KETTLE)):pin(p,h)
    with ZipFile(terrain) as z,ZipFile(slate) as slate_z,ZipFile(kettle) as kettle_z:
        for other, index in ((slate_z,0),(kettle_z,1)):
            n=SITES[index][1]
            if z.read(n)!=other.read(n):raise ValueError('Field Anvil differs from prior authored native witness')
        g,_=exact_graph(z,json.loads(z.read('geometry-receipt.json'))['regions'],(-2150,-590,-2530,-320),set())
        reads=[]
        for label,n,stand,target,mat,note in SITES:
            _,ax,az,_=n.split('.')
            blocks=read_region(z.read(n),int(ax),int(az))
            x,y,w=stand;floor=blocks.get((x,y-1,w))
            if blocks.get(target)!=mat or not floor or any((x,y+i,w) in blocks for i in range(3)):
                raise ValueError(f'{label}: exact floor/target/clearance differs')
            end=tuple(Fraction(k)+Fraction(1,2) for k in target)
            results=[]
            for dx,dz in ((0,0),(.15,.12),(-.15,-.12)):
                eye=tuple(Fraction(str(k)) for k in (x+.5+dx,y+1.62,w+.5+dz))
                ray=voxels_between(eye,end)
                hit=next((p for p in (*ray,target) if p in blocks),None)
                if hit!=target:raise ValueError(f'{label}: first solid {hit} is not {target}')
                results.append(round(dist(eye,end),3))
            reads.append(dict(site=label,stand=stand,target=target,material=mat,floor=floor,aimDistances=results,note=note))
    stops=[HOME,*(r[2] for r in SITES),ANCHOR]
    legs=[distances(g,a,{b})[b] for a,b in zip(stops,stops[1:])]
    base=distances(g,HOME,{ANCHOR})[ANCHOR]
    if sum(legs)-base<100 or min(legs)<100:raise ValueError('Investigation lacks meaningful extra dry travel')
    return dict(geometry=TERRAIN,observations=reads,dryLegEdges=legs,
                baseOuterApproach=base,viaSurveyOuterApproach=sum(legs),additionalDryEdges=sum(legs)-base,
                authority='one operator-selected issued Articuno adventure profile',registrationByDefault=False,
                rewards=False,runtimeTested=False)


def build(report):
    f={}
    def put(k,*lines):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def need(s):return f'execute unless {s} run return 0'
    def set_(name,value,target='@s'):return f'scoreboard players set {target} {name} {value}'
    def say(text):return 'tellraw @s '+json.dumps({'text':text})
    def xyz(v):return ' '.join(map(str,v))
    ctl='owaw_ctl'; use='owaw_read'; stage='owaw_stage'
    armed=f'score #armed {ctl} matches 1'
    canonical='score #armed owca_gate matches 1'
    bound=f'score @s owze_id = #profile {ctl}'
    base='entity @s[type=minecraft:player,tag=owze.issued,gamemode=adventure,nbt={DeathTime:0s},scores={owz_realm=1,owz_entry_safe=..0,owze_id=1..,owzp_lv=3..10}]'
    reset=(f'scoreboard players reset * {use}',f'scoreboard players reset * {stage}')
    f['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'ORIGINS | Private Articuno Waterworks (OFF)'}})
    f['waterworks-survey.json']=json.dumps(report,sort_keys=True)
    for k in ('load','tick'):f[f'data/minecraft/tags/function/{k}.json']=json.dumps({'values':[f'{NS}:{k}']})
    put('load',*(f'scoreboard objectives add {x} {t}' for x,t in ((ctl,'dummy'),(use,'trigger'),(stage,'dummy'))),call('operator/disarm'))
    put('operator/disarm',set_(ctl,0,'#armed'),set_(ctl,0,'#profile'),*reset,'return 1')
    put('operator/arm',need(canonical),need('dimension minecraft:overworld'),need(base),
        f'execute if {armed} run return 0',*reset,
        f'scoreboard players operation #profile {ctl} = @s owze_id',set_(stage,0),set_(ctl,TTL,'#time'),
        set_(ctl,1,'#armed'),say('Private survey ready. Start inside Driftglass Watch.'),'return 1')
    # One online qualifying issued identity; count zero or duplicates closes immediately.
    put('tick',need(armed),f'execute unless {canonical} run return run {call("operator/disarm")}',
        f'scoreboard players remove #time {ctl} 1',
        f'execute if score #time {ctl} matches ..0 run return run {call("operator/disarm")}',set_(ctl,0,'#count'),
        f'execute as @a at @s if dimension minecraft:overworld if {base} if {bound} run scoreboard players add #count {ctl} 1',
        f'execute unless score #count {ctl} matches 1 run return run {call("operator/disarm")}',
        set_(ctl,0,"#session"),
        f'execute as @a at @s if dimension minecraft:overworld if {base} if {bound} if score @s {stage} matches 0..2 run scoreboard players set #session {ctl} 1',
        f'execute unless score #session {ctl} matches 1 run return run {call("operator/disarm")}',
        f'execute as @a at @s if dimension minecraft:overworld if {base} if {bound} run {call("player")}',
        *(f'scoreboard players reset @a[scores={{{use}={v}}}] {use}' for v in ('1..','..-1')))
    lines=[]
    for i,r in enumerate(report['observations']):
        x,y,z=r['stand'];target=r['target'];t=xyz(target)
        # Actual eye-local aim, no supplied yaw, no synthetic hit or orientation.
        switch=f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.49,nbt={{OnGround:1b}}]'
        lines.append(f'execute if score @s {stage} matches {i} if {switch} run return run {call(f"site/{i}")}')
        put(f'site/{i}',need(armed),need(canonical),need(bound),need(base),need(switch),
            f'execute if score @s {use} matches 1 run return run {call(f"inspect/{i}")}',
            f'scoreboard players enable @s {use}',f'title @s actionbar '+json.dumps({'text':f'{r["site"]} | Face the landmark, then /trigger {use}'}),'return 1')
        put(f'inspect/{i}',need(armed),need(canonical),need(bound),need(base),need(switch),need(f'score @s {stage} matches {i}'),
            need(f'score @s {use} matches 1'),need(f'loaded {x} {y} {z}'),need(f'loaded {t}'),
            need(f'block {x} {y-1} {z} minecraft:{r["floor"]}'),
            *(need(f'block {x} {y+k} {z} minecraft:air') for k in range(3)),
            need(f'block {t} minecraft:{r["material"]}'),
            set_(ctl,0,'#ray'),set_(ctl,0,'#hit'),
            f'execute anchored eyes positioned ^ ^ ^ anchored feet run {call(f"cast/{i}")}',
            need(f'score #hit {ctl} matches 1'),say(r['note']),
            call('operator/disarm') if i==2 else set_(stage,i+1),'return 1')
        X,Y,Z=target
        put(f'cast/{i}',f'execute unless loaded ~ ~ ~ run return 0',
            f'execute if block ~ ~ ~ minecraft:{r["material"]} align xyz positioned ~0.5 ~0.5 ~0.5 '
            f'if entity @s[distance=..13] if predicate {NS}:target_{i} run return run {call("hit")}',
            'execute unless block ~ ~ ~ minecraft:air run return 0',
            f'scoreboard players add #ray {ctl} 1',f'execute if score #ray {ctl} matches 130.. run return 0',
            f'execute positioned ^ ^ ^0.1 run return run {call(f"cast/{i}")}')
        bounds={k:{'min':n,'max':n+1} for k,n in zip(('x','y','z'),target)}
        f[f'data/{NS}/predicate/target_{i}.json']=json.dumps({
            'condition':'minecraft:location_check','predicate':{'position':bounds}})
    put('hit',set_(ctl,1,'#hit'),'return 1')
    put('player',*lines,f'scoreboard players reset @s {use}','return 0')
    return f


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for name in ('terrain','slate','kettle','report','out'):a.add_argument('--'+name,type=Path,required=True)
    a.add_argument('--private-unarmed',action='store_true',required=True)
    v=a.parse_args()
    proof=survey(v.terrain,v.slate,v.kettle)
    with v.report.open('x') as f:json.dump(proof,f,indent=2);f.write('\n')
    export(build(proof),v.out)
