"""One opt-in Zapdos L1–3 field journal on signed early and second habitats."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import dist, floor
from pathlib import Path
from zipfile import ZipFile

from canonical_field_signs import retreat_route
from canonical_stormfern import ANCHORS
from gustbreak_private_habitats import read_region
from leegrass_private_habitat import BED as LEE_BED, RETREAT as LEE_RETREAT, STAND as LEE_STAND
from rushwater_private_pilot import BED as RUSH_BED, STAND as RUSH_STAND
from slagveil_private_habitat import CAT, TEN, pin
from ten_field_coverage import distances, exact_graph
from wildlife_bridge import export

NS = 'origins_zapdos_field_ledger'
TAG = 'owzh.opt_in'
ACCOUNT = 'owze_id'
DUNGEON = (1534,69,672)  # Reedglass approach, not an unlock or boss receipt.
HOME = (672,79,290)
RUSH_RETREAT = (919,69,614)
LEDGER = (
    dict(key='lee', name='Leegrass Moss Seam', region='region/r.1.0.mca',
         digest='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9',
         rx=1,rz=0, bed=LEE_BED, stand=LEE_STAND, retreat=LEE_RETREAT[-1], family='F004', root='Pidgey',level=2),
    dict(key='rush', name='Rushwater Open Bank', region='region/r.1.1.mca',
         digest='88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6',
         rx=1,rz=1, bed=RUSH_BED, stand=RUSH_STAND, retreat=RUSH_RETREAT,family='F059',root='Spearow',level=2),
)


def geometry(ten, cat):
    pin(ten,TEN)
    pin(cat,CAT)
    roster={v['id']:v for v in json.loads(cat.read_text())['registry']}
    witnesses={}
    with ZipFile(ten) as z:
        regions=json.loads(z.read('geometry-receipt.json'))['regions']
        graph,_=exact_graph(z,regions,(605,2530,-1050,870),set())
        want={DUNGEON}|{s['stand'] for s in LEDGER}|{s['retreat'] for s in LEDGER}
        home=distances(graph,HOME,want)
        if want-home.keys():
            raise ValueError('Signed field ledger objective has no dry Stormlee connection')
        for s in LEDGER:
            raw=z.read(s['region'])
            if sha256(raw).hexdigest()!=s['digest']:
                raise ValueError('Signed native region mismatch')
            world=read_region(raw,s['rx'],s['rz'])
            row=roster[s['family']]
            if row['species']!=s['root'] or 'Zapdos' not in row['realms']:
                raise ValueError('Expected Stage I Zapdos-compatible root')
            x,y,z0=s['bed']
            stand=s['stand']
            a,b,c=stand
            bed=[(u,y,w) for u in range(x-1,x+2) for w in range(z0-1,z0+2)]
            pins=[]
            for u,v,w in (stand,*bed,s['retreat']):
                support=world.get((u,v-1,w))
                if support not in {'moss_block','tuff','polished_tuff','blackstone','andesite',
                                   'polished_andesite','basalt','smooth_basalt','clay'} or any((u,v+h,w) in world for h in range(3)):
                    raise ValueError(f'Wet/blocked footing at {(u,v,w)}')
                pins.append((u,v,w,support))
            origin=(a+.5,b+1.62,c+.5)
            target=(x+.5,y+.4,z0+.5)
            ray=sorted({tuple(floor(p+(q-p)*i/200) for p,q in zip(origin,target,strict=True))
                        for i in range(201)})
            if any(p in world for p in ray) or dist(origin,target)<5 or dist(origin,target)>9:
                raise ValueError('No independent dry observation line')
            other=[]
            if s['key']=='rush':
                walk=retreat_route(world,stand,RUSH_RETREAT)['cells']
                other=[p for k,host,foot in ANCHORS for p in (host,foot)]
            else:
                walk=LEE_RETREAT[LEE_RETREAT.index(stand):]
            walk=[tuple(p) for p in walk]
            if (walk[0]!=stand or walk[-1]!=s['retreat']
                    or any(not graph.get((u,w),0)&(1<<(v+64)) for u,v,w in walk)
                    or any(abs(u-x0)+abs(w-z1)!=1 or abs(v-y0)>1 for
                           (u,v,w),(x0,y0,z1) in zip(walk,walk[1:]))):
                raise ValueError('No dry reciprocal signed withdrawal')
            minimum=min((max(abs(u-i),abs(w-k)) for u,v,w in (stand,*bed,*walk)
                         for i,j,k in other),default=None)
            if minimum is not None and minimum<3:
                raise ValueError('Resource stance conflicts with hunt or withdrawal')
            witnesses[s['key']]=dict(pins=pins,ray=ray,rayLength=round(dist(origin,target),3),
                     withdraw=walk,withdrawEdges=len(walk)-1,dryEdgesFromStormlee=home[stand],
                     nearestExistingWorkFace=minimum,stageI=s['family'],stageII=row['approval'],
                     specimen=s['root'],level=s['level'],region=s['digest'])
    return dict(habitats=witnesses,terrain=TEN,roster=CAT,reedglassApproachDryEdges=home[DUNGEON],
                privateOnly=True,naturalSpawnEnabled=False,defaultOff=True,
                livePlayerOrBattleVerified=False)


def build(proof, *, stock=False):
    f={}
    def put(path,*body):f[f'data/{NS}/function/{path}.mcfunction']='\n'.join(body)+'\n'
    def call(path):return f'function {NS}:{path}'
    def need(condition):return f'execute unless {condition} run return 0'
    def tell(text):return 'tellraw @s '+json.dumps({'text':text})
    def tip(text):return 'title @s actionbar '+json.dumps({'text':text})
    legacy=tuple(f'execute if score #pilot {prefix}_gate matches 1 run return 0'
                 for prefix in ('owlg','owhr'))
    def xyz(p):return ' '.join(str(v) for v in p)
    player=('@s[type=minecraft:player,gamemode=adventure,tag=owze.issued,tag='+TAG+
            ',nbt={OnGround:1b,DeathTime:0s},scores={owz_realm=2,owz_entry_safe=..0,owze_id=1..,owzp_lv=1..3}]')
    armed='score #armed owzh_state matches 1'
    canonical='score #armed owca_gate matches 1'
    entity='minecraft:husk' if stock else 'cobblemon:pokemon'
    def phase(n):return f'score #phase owzh_state matches {n}'
    def phase_set(n):return f'scoreboard players set #phase owzh_state {n}'
    owner=f'score @s {ACCOUNT} = #owner owzh_state'
    def at(p,d=.48):
        a,b,c=p
        return f'entity @s[x={a+.5},y={b},z={c+.5},distance=..{d:g}]'
    def bed_at(p):
        x,y,z=p; return f'positioned {x+.5} {y} {z+.5}'
    def pinning(pins):
        return tuple(line for x,y,z,m in pins for line in (
            need(f'loaded {x} {y} {z}'),need(f'block {x} {y-1} {z} minecraft:{m}'),
            *(need(f'block {x} {y+k} {z} minecraft:air') for k in range(3))))
    def scoped(n,p):
        return need(call('eligible')),need(phase(n)),need(owner),need(at(p))
    def request(n,p):
        return (*scoped(n,p),need('score @s owzh_read matches 1'))
    f['pack.mcmeta']='{"pack":{"pack_format":48,"description":"Private Zapdos Field Ledger (OFF)"}}'
    if not stock:
        for t in ('load','tick'):
            f[f'data/minecraft/tags/function/{t}.json']=json.dumps({'values':[f'{NS}:{t}']})
    f['origins-zapdos-field-ledger-proof.json']=json.dumps(dict(proof,
        maxSimultaneousSpecimens=2,maxAttemptsPerSpecimen=1,maximumProfiles=1,
        sprintOrFlightRequired=False,inventoryXpLootOrClassChanged=False),sort_keys=True)
    put('load','scoreboard objectives add owzh_state dummy','scoreboard objectives add owzh_read trigger',
        'scoreboard players set #armed owzh_state 0','scoreboard players add #phase owzh_state 0',
        'scoreboard players add #owner owzh_state 0','scoreboard players reset * owzh_read')
    put('operator/arm',need(canonical),*legacy,need(phase(0)),need('score #owner owzh_state matches 0'),
        'scoreboard players set #armed owzh_state 1','return 1')
    put('operator/disarm','scoreboard players set #armed owzh_state 0',
        'scoreboard players reset * owzh_read','return 1')
    put('eligible',need(armed),need(canonical),*legacy,need('dimension minecraft:overworld'),need(f'entity {player}'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0','return 1')
    put('tick',need(armed),f'execute unless {canonical} run return run '+call('operator/disarm'),
        'execute as @a[tag='+TAG+'] at @s run '+call('player'),
        'scoreboard players reset @a[scores={owzh_read=1..}] owzh_read',
        'scoreboard players reset @a[scores={owzh_read=..-1}] owzh_read')
    leo,rush=LEDGER
    put('player',need(call('eligible')),
        *(f'execute if {phase(n)} if {at(p)}'+(f' if {owner}' if n else '')+' run '+call(fn)
          for n,p,fn in ((0,leo['stand'],'hint/lee_request'),(1,leo['stand'],'hint/lee_read'),
             (2,leo['retreat'],'withdraw/lee'),(3,rush['stand'],'hint/rush_request'),
             (4,rush['stand'],'hint/rush_read'),(5,rush['retreat'],'withdraw/rush'))))
    for i,s in enumerate(LEDGER):
        key=s['key']; name=s['name']; root=s['root']; stand=s['stand']; bed=s['bed']; retreat=s['retreat']
        geom=proof['habitats'][key]
        start=3*i; reading=start+1; leaving=start+2
        core=f'type={entity},nbt={{Pokemon:{{Species:"cobblemon:{root.lower()}",Level:{s["level"]},PokemonData:["uncatchable"]}}}}'
        tag='owzh.'+key+'_specimen'
        exact=f'@e[{core},distance=..1.4]'
        chosen=f'@e[{core},tag={tag},distance=..1.4]'
        at_bed=bed_at(bed)
        put(f'hint/{key}_request',tip(f'{name} | /trigger owzh_read to request the private {root} observation.'),
            f'execute if score @s owzh_read matches 1 run return run '+call(f'spawn/{key}'),
            'scoreboard players enable @s owzh_read')
        put(f'hint/{key}_read',tip(f'{name} | Face the habitat bed, then /trigger owzh_read to record {root}.'),
            f'execute if score @s owzh_read matches 1 run return run '+call(f'read/{key}'),
            'scoreboard players enable @s owzh_read')
        auth=(need(call('eligible')),need(phase(0)),need(at(stand)),
              need('score #owner owzh_state matches 0'),need('score @s owzh_read matches 1')) if not i else request(start,stand)
        put(f'spawn/{key}',*auth,*pinning(geom['pins'][:-1]),
            f'execute {at_bed} if entity @a[distance=..4] run return 0',
            f'execute {at_bed} if entity @e[type={entity},distance=..8] run return 0',
            *((f'scoreboard players operation #owner owzh_state = @s {ACCOUNT}',) if not i else ()),
            phase_set(-1), # Fail closed globally if the bounded attempt cannot prove identity.
            f'execute {at_bed} run function {NS}:macro/{key} {{species:"{root.lower()}"}}',
            'scoreboard players set #count owzh_state 0',
            f'execute {at_bed} store result score #count owzh_state if entity {exact}',
            need('score #count owzh_state matches 1'),
            f'execute {at_bed} run tag {exact} add {tag}',
            f'execute {at_bed} unless entity {chosen} run return 0',
            phase_set(reading),tell(f'{root} is present. Observe from the signed stand, not the bed.'),
            'return 1')
        put(f'macro/{key}','return 0' if stock else f'$spawnpokemon $(species) level={s["level"]} uncatchable')
        # Vanilla 1.21.1 PlayerPredicate.looking_at raycasts from the real
        # server player's eyes and also checks hasLineOfSight on the hit.
        nbt=(f'{{Tags:["{tag}"],Pokemon:{{Species:"cobblemon:{root.lower()}",'
             f'Level:{s["level"]},PokemonData:["uncatchable"]}}}}')
        look=dict(condition='minecraft:entity_properties',entity='this',
                  predicate=dict(type_specific=dict(type='minecraft:player',
                      looking_at=dict(type=entity,nbt=nbt))))
        f[f'data/{NS}/predicate/see_{key}.json']=json.dumps(look,sort_keys=True)
        if stock:
            # Official VanillaPackAudit decodes the same loot condition when
            # embedded in an inert parser-only tick criterion. Not installable.
            f[f'data/{NS}/advancement/parser_only_{key}.json']=json.dumps({
                'criteria':{'codec':{'trigger':'minecraft:tick','conditions':{'player':[look]}}}},
                sort_keys=True)
        put(f'read/{key}',*request(reading,stand),*pinning(geom['pins'][:-1]),
            *(need(f'block {xyz(p)} minecraft:air') for p in geom['ray']),
            f'execute {at_bed} unless entity {chosen} run return 0',
            need(f'predicate {NS}:see_{key}'),phase_set(leaving),
            tell(f'{root} recorded. Withdraw to '+('the Leegrass trail notch.' if not i else 'Rushwater Entrance Bank.')),
            'return 1')
        put(f'withdraw/{key}',*scoped(leaving,retreat),*pinning(geom['pins'][-1:]),
            phase_set(leaving+1),tell('Continue east to Rushwater Open Bank.' if not i else
                    'Zapdos Field Ledger complete. Reedglass Sluice remains a separate expedition.'),
            *((call('operator/disarm'),) if i else ()), 'return 1')
    return f


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('terrain','catalog','out'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--parser-fixture',type=Path)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.out.exists() or (a.parser_fixture and (a.parser_fixture==a.out or a.parser_fixture.exists()
            or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip'))):
        p.error('Require fresh separate output and parser-only filenames')
    proof=geometry(a.terrain,a.catalog)
    export(build(proof),a.out)
    if a.parser_fixture:
        export(build(proof,stock=True),a.parser_fixture)


if __name__=='__main__':
    main()
