"""Read-only wildlife observation/withdrawal alternative between Kettlecut and Iceglass."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import read_region
from kettlecut_private_habitats import SITES as KETTLE
from outwash_starter_habitats import MOD, sense
from slagveil_private_habitat import CAT, TEN, pin
from ten_field_coverage import distances, exact_graph
from hangingwater_cirque import TRAILS, grid, world
from wildlife_bridge import export

REGION = 'region/r.-4.-4.mca'
REGION_SHA = 'c08a400948fe4c7d681d692874602c341bd351bedbc6a23d1487758de5979469'
SOURCE = 'b03a900a21be84e7658f3d4e543258855896edd0a60df64ddb6719ba4c0d3531'
HOME = (-1176,116,-502)
MORAINE = (-1791,84,-1092)
ICEGLASS = (-1450,123,-1902)
NS = 'origins_hangingwater_snom_survey'
TAG = 'owhc.opt_in'
SPECIMEN_TAG = 'owhc.specimen'
COURSE = ((-1650,118,-1687),(-1649,118,-1687),(-1648,118,-1687),(-1647,119,-1687),
          (-1646,119,-1687),(-1645,120,-1687),(-1644,120,-1687),(-1643,121,-1687),
          (-1642,121,-1687),(-1642,121,-1686),(-1642,121,-1685),(-1642,122,-1684),
          (-1642,122,-1683),(-1642,122,-1682))
BED, STAND, RETURN = COURSE[0], COURSE[5], COURSE[-1]
DRY = {'tuff','stone','calcite','andesite','polished_tuff','snow_block','deepslate'}


def verify(ten, cirque, catalog, mod):
    for p,h in ((ten,TEN),(cirque,SOURCE),(catalog,CAT),(mod,MOD)):
        pin(p,h)
    recipe=json.loads(cirque.read_text())
    signed={name:[world(p) for p in grid(seq)] for name,seq in TRAILS.items()}
    if (recipe['trail_states']!={k:len(seq) for k,seq in signed.items()} or recipe['level_band']!=[4,6]
            or recipe['nodes_registered'] or recipe['mobs_registered']):
        raise ValueError('Expected exact dry unregistered Hangingwater authoring source')
    with ZipFile(ten) as z:
        raw=z.read(REGION)
        if sha256(raw).hexdigest()!=REGION_SHA:
            raise ValueError('Exact decoded Hangingwater region required')
        graph,_=exact_graph(z,json.loads(z.read('geometry-receipt.json'))['regions'],(-2140,0,-2410,-320),set())
    blocks=read_region(raw,-4,-4)
    row=next(r for r in json.loads(catalog.read_text())['registry'] if r['id']=='F023')
    with ZipFile(mod) as j:
        stock=json.loads(j.read('data/cobblemon/species/generation8/snom.json'))
    if (row['species']!='Snom' or row['class']!='Mage' or 'Articuno' not in row['realms']
            or stock['name']!='Snom' or not stock['implemented']
            or (stock['primaryType'],stock['secondaryType'])!=('ice','bug')):
        raise ValueError('Wrong approved Stage I root/runtime or proposed Stage II role')
    x,y,z=BED
    pads=[(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
    trail={p for seq in signed.values() for p in seq}
    protected={(x,z) for x,y,z in trail}|{(x,z) for (x,y,z),m in blocks.items()
                    if m.endswith('_ore') or m in {'copper_block','stone_bricks','deepslate_bricks','spruce_planks'}}
    def stance(p):
        x,y,z=p;m=blocks.get((x,y-1,z))
        if m not in DRY or any((x,y+k,z) in blocks for k in range(3)):
            raise ValueError(f'Invalid cirque support and clearance {p}')
        return m
    rays=sense(STAND,BED)
    if (RETURN not in signed['High dry benches'] or STAND in trail or not 5<rays[0]<8
            or dist(STAND,BED)<5 or any(p in blocks for p in rays[1])):
        raise ValueError('No verified off-trail eye/withdrawal approach')
    for i,p in enumerate(COURSE):
        stance(p)
        x,y,z=p
        if i<len(COURSE)-1 and (x,z) in protected:
            raise ValueError('Cirque branch overlaps route or existing work')
        if i:
            a,b,c=COURSE[i-1]
            if abs(x-a)+abs(z-c)!=1 or abs(y-b)>1:
                raise ValueError('Non-reciprocal cirque retreat')
    margin=min(max(abs(a-u),abs(c-v)) for a,_,c in pads for u,v in protected)
    floors=[stance(p) for p in pads]
    if margin<5 or floors.count('snow_block')<7 or stance(BED)!='snow_block':
        raise ValueError('No exact snowdrift bed with signed separation')
    wants={MORAINE,ICEGLASS,STAND,*(s['stand'] for s in KETTLE.values())}
    home=distances(graph,HOME,wants)
    if wants-home.keys():
        raise ValueError('Disconnected named progression')
    before=distances(graph,MORAINE,{STAND})[STAND]
    after=distances(graph,STAND,{ICEGLASS})[ICEGLASS]
    k={s['species']:home[s['stand']] for s in KETTLE.values()}
    if not home[MORAINE]<min(k.values())<=max(k.values())<home[STAND]<home[ICEGLASS]:
        raise ValueError('Candidate no longer bridges Kettlecut and Iceglass')
    return dict(site='Hangingwater Snowlip',species='Snom',family='F023',stageII=row['approval'],
                stageIIRole=row['class'],registryType=['ice','bug'],level=5,bed=BED,stand=STAND,
                dryHomeEdges=home[STAND],fromMoraineDryEdges=before,toIceglassDryEdges=after,
                withdraw=COURSE[COURSE.index(STAND):],bedExit=COURSE,eyeRayVoxels=rays[1],
                eyeDistance=round(rays[0],3),minBedProtection=margin,
                pins=[(*p,stance(p)) for p in (STAND,*pads,RETURN)],
                originalBrackets=dict(moraine=home[MORAINE],kettlecut=k,iceglass=home[ICEGLASS]),
                dominantFloor='snow_block',dominantFloorCount=floors.count('snow_block'),
                region=REGION_SHA,terrain=TEN,defaultOff=True,naturalGeneration=False,
                runtimeTested=False,includesSpecimenProvider=False,noRewards=True)


def build(proof,stock=False):
    f={}
    def put(k,*rows):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(rows)+'\n'
    def call(k):return f'function {NS}:{k}'
    def need(rule):return f'execute unless {rule} run return 0'
    def say(msg):return 'tellraw @s '+json.dumps({'text':msg})
    def where(p):
        x,y,z=p
        return f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.55]'
    def pins(rows):
        return tuple(line for x,y,z,m in rows for line in (
            need(f'loaded {x} {y} {z}'),need(f'block {x} {y-1} {z} minecraft:{m}'),
            *(need(f'block {x} {y+k} {z} minecraft:air') for k in range(3))))
    f['pack.mcmeta']='{"pack":{"pack_format":48,"description":"Hangingwater Snowlip observation only (OFF)"}}'
    f['origins-hangingwater-snom-proof.json']=json.dumps(proof,sort_keys=True)
    if not stock:
        for k in ('load','tick'):
            f[f'data/minecraft/tags/function/{k}.json']=json.dumps({'values':[f'{NS}:{k}']})
    armed='score #armed owhc_ctl matches 1'
    canonical='score #armed owca_gate matches 1'
    eligible=('@s[type=minecraft:player,tag=owze.issued,tag='+TAG+
              ',gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},'
              'scores={owz_realm=1,owz_entry_safe=..0,owze_id=1..,owzp_lv=5..6}]')
    root='minecraft:husk' if stock else 'cobblemon:pokemon'
    nbt='{Pokemon:{Species:"cobblemon:snom",Level:5,PokemonData:["uncatchable"]}}'
    sel=f'@e[type={root},tag={SPECIMEN_TAG},nbt={nbt},distance=..1.4]'
    x,y,z=BED; here=f'positioned {x+.5} {y} {z+.5}'
    aimed=dict(condition='minecraft:entity_properties',entity='this',predicate=dict(
         type_specific=dict(type='minecraft:player',looking_at=dict(type=root,nbt=nbt[:-1]+f',Tags:["{SPECIMEN_TAG}"]}}'))))
    f[f'data/{NS}/predicate/see_snom.json']=json.dumps(aimed)
    if stock:
        f[f'data/{NS}/advancement/parser_only.json']=json.dumps({'criteria':{'p':{
            'trigger':'minecraft:tick','conditions':{'player':[aimed]}}}})
    wipe=('scoreboard players reset * owhc_read','scoreboard players reset * owhc_until',
          'scoreboard players reset * owhc_observer')
    put('load','scoreboard objectives add owhc_ctl dummy','scoreboard objectives add owhc_until dummy',
        'scoreboard objectives add owhc_observer dummy',
        'scoreboard objectives add owhc_read trigger','scoreboard players set #armed owhc_ctl 0',*wipe)
    put('operator/arm',need(canonical),'scoreboard players set #armed owhc_ctl 1','return 1')
    put('operator/disarm','scoreboard players set #armed owhc_ctl 0',*wipe,'return 1')
    put('eligible',need(armed),need(canonical),need('dimension minecraft:overworld'),
        need(f'entity {eligible}'),'execute if entity @s[nbt={Health:0.0f}] run return 0','return 1')
    put('tick',need(armed),f'execute unless {canonical} run return run '+call('operator/disarm'),
        'execute store result score #now owhc_ctl run time query gametime',
        f'execute as @a[tag={TAG}] at @s run '+call('player'),
        'scoreboard players reset @a[scores={owhc_read=1..}] owhc_read',
        'scoreboard players reset @a[scores={owhc_read=..-1}] owhc_read')
    put('player',
        'execute if score @s owhc_until <= #now owhc_ctl run '+call('clear'),
        'execute if score @s owhc_until > #now owhc_ctl unless score @s owhc_observer = @s owze_id run '+call('clear'),
        # Cancel a pending view on realm/dimension/death/role loss. Do not
        # cancel on ordinary airborne movement between the exact endpoints.
        f'execute unless dimension minecraft:overworld run return run {call("clear")}',
        'execute unless entity @s[gamemode=adventure,tag=owze.issued,nbt={DeathTime:0s},scores={owz_realm=1,owz_entry_safe=..0,owze_id=1..,owzp_lv=5..6}] run return run '+call('clear'),
        need(call('eligible')),
        f'execute if {where(RETURN)} if score @s owhc_until > #now owhc_ctl run return run '+call('return'),
        f'execute if {where(STAND)} unless score @s owhc_until > #now owhc_ctl run '+call('prompt'))
    put('clear','scoreboard players reset @s owhc_until','scoreboard players reset @s owhc_read',
        'scoreboard players reset @s owhc_observer','return 1')
    put('prompt',need(call('eligible')),need(where(STAND)),
        'title @s actionbar {"text":"Hangingwater Snowlip | Face the snow bed and /trigger owhc_read."}',
        'execute if score @s owhc_read matches 1 run return run '+call('read'),
        'scoreboard players enable @s owhc_read','return 1')
    put('read',need(call('eligible')),need(where(STAND)),need('score @s owhc_read matches 1'),
        'execute if score @s owhc_until > #now owhc_ctl run return 0',
        *pins(proof['pins'][:-1]),*(need('block '+' '.join(map(str,p))+' minecraft:air') for p in proof['eyeRayVoxels']),
        'scoreboard players set #count owhc_ctl 0',
        f'execute {here} store result score #count owhc_ctl if entity {sel}',
        'execute unless score #count owhc_ctl matches 1 run '+say('No verified Snom at the Snowlip. Leave the bed undisturbed.'),
        need('score #count owhc_ctl matches 1'),need(f'predicate {NS}:see_snom'),
        'scoreboard players operation @s owhc_observer = @s owze_id',
        'scoreboard players operation @s owhc_until = #now owhc_ctl',
        'scoreboard players add @s owhc_until 600',
        say('Snom recorded. Take the dry rise to High Dry Benches to close this observation.'),
        'return 1')
    put('return',need(call('eligible')),need(where(RETURN)),
        need('score @s owhc_until > #now owhc_ctl'),need('score @s owhc_observer = @s owze_id'),
        *pins(proof['pins'][-1:]),
        call('clear'),say('Returned to High Dry Benches. Observation closed; Iceglass Relay remains separate.'),
        'return 1')
    return f


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','cirque','catalog','mod','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--private-read-only-proposal',action='store_true',required=True)
    a=p.parse_args()
    if a.output.exists():
        p.error('Require a new private output directory')
    proof=verify(a.ten,a.cirque,a.catalog,a.mod)
    a.output.mkdir()
    export(build(proof),a.output/'Hangingwater-Snowlip-OFF.zip')
    export(build(proof,stock=True),a.output/'Hangingwater-Snowlip-DO-NOT-INSTALL.zip')
    (a.output/'Hangingwater-Snowlip-Coverage.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    main()
