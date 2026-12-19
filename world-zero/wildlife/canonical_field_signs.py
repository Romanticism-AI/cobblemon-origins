"""Build private canonical Field Signs: documented habitat readings, never spawn or award."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import sys

from continental_hunt import HUNT_LEVELS, SEEDS, compile_inputs, read, read_habitat_proof
from wildlife_bridge import AIR, CODES, FLOOR, export

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from canonical_tool_issue import TAGS as TOOL_ISSUED_TAGS

NS='origins_field_signs'
P='owfs_'
# Two authored standstones per pocket: don't grow the interactive area to all possible spawn pads.
PADS=(
    ((-1294,105,-455),(-1276,105,-440)),
    ((925,70,571),(942,70,576)),
    ((-1004,87,619),(-1012,86,623)),
)
CLUES=(
    ('Scuffed snow along this bed. Swinub use the sheltered hollow; leave room if one is cornered.',
     'Sheltered ledges hide fresh trails. Return along the lower bed instead of climbing the rim.'),
    ('Scratches along the dry shelf. Spearow watch exposed banks; give an occupied bank a wide berth.',
     'The channel bends beside a second shelf. Follow dry ground; do not cross a wet channel for a sighting.'),
    ('Shallow prints follow the dry shade. Numel use the stony benches; do not crowd a resting animal.',
     'The outer shelf looks back over the scrape. Follow the dry bench rather than the hot-looking gully.'),
)

# Names denote authored route landmarks, not PvE-safe zones. Ember's ledge is
# inside the pocket; the road joins are beyond this pack's writable evidence.
RETREATS=(
    (('mouth','Frostpine mouth',(-1285,108,-472)),('rear','Frostpine rear seam',(-1285,105,-436))),
    (('entry','Rushwater entrance bank',(919,69,614)),('retreat','Rushwater second bank',(959,67,612))),
    (('quiet_ledge','Ember Scrape regroup ledge',(-1017,86,627)),)*2,
)
ROUTE_FLOOR=FLOOR|{'polished_tuff'}
ROUTE_MAX=96
COMPASS={(1,0):'east',(-1,0):'west',(0,1):'south',(0,-1):'north'}
APPROACH={
    'passive':'Field advice: approach slowly and leave the exit clear.',
    'defensive':'Field advice: leave an escape route and do not strike first.',
    'aggressive':'Field advice: watch from the edge of the territory and back out along the dry approach.',
}


def retreat_route(block,start,end):
    """Exact standable cells; ascending/descending steps require extra headroom."""
    def clear(p):
        return p not in block or block[p]=='air'
    def support(p):
        x,y,z=p
        return block.get((x,y-1,z))
    def stand(p):
        x,y,z=p
        return support(p) in ROUTE_FLOOR and clear(p) and clear((x,y+1,z))
    if not stand(start) or not stand(end):
        raise ValueError('retreat endpoint is not standable')
    prev={start:None}
    pending=deque([start])
    while pending:
        p=pending.popleft()
        if p==end:
            break
        x,y,z=p
        for dx,dz in ((1,0),(0,1),(-1,0),(0,-1)):
            for step in (0,1,-1):
                n=(x+dx,y+step,z+dz)
                if n not in prev and stand(n) and clear((x,max(y,n[1])+1,z)) and clear((n[0],max(y,n[1])+1,n[2])):
                    prev[n]=p
                    pending.append(n)
    if end not in prev:
        raise ValueError('retreat is not connected by dry terrain')
    cells=[]
    cur=end
    while cur is not None:
        cells.append(cur)
        cur=prev[cur]
    cells.reverse()
    if not 1<len(cells)<=ROUTE_MAX:
        raise ValueError('retreat length out of bounds')
    witnesses={(x,y,z):'air' for x,y,z in cells}
    for x,y,z in cells:
        witnesses[x,y-1,z]=support((x,y,z))
        witnesses[x,y+1,z]='air'
    for a,b in zip(cells,cells[1:]):
        hi=max(a[1],b[1])+1
        for x,_,z in (a,b):
            witnesses[x,hi,z]='air'
    if any(block.get(pos,'air')!=material for pos,material in witnesses.items()):
        raise ValueError('retreat witness contradicts sparse terrain')
    checkpoints=[*cells[5:-1:5],cells[-1]]
    return {'steps':len(cells)-1,'cells':cells,'checkpoints':checkpoints,
            'witnesses':[(*pos,witnesses[pos]) for pos in sorted(witnesses)]}



def materialize(raw):
    block={}
    for c in raw['chunks']:
        for x,z,y,hi,material in c['columns']:
            for h in range(y,hi+1):
                q=(16*c['cx']+x,h,16*c['cz']+z)
                if q in block:
                    raise ValueError('overlapping habitat voxel')
                block[q]=material
    return block


def verify(catalog,routes,hunts):
    report,_=compile_inputs(catalog,routes,hunts)
    profiles=[]
    for row,seed,feet,clues,retreats in zip(report['sites'],SEEDS,PADS,CLUES,RETREATS,strict=True):
        folder,proof_name,proof_key,realm,*_=seed
        if row['realm']!=realm or row['site']!=folder:
            raise ValueError('field report and source disagree')
        block=materialize(json.loads(read(hunts/(folder+'-Sparse-Job.json'),row['sparse_job_sha256'])))
        proof,_=read_habitat_proof(hunts/proof_name,proof_key,realm,seed[-3])
        pads=[]
        for (x,y,z),clue,(anchor,name,point) in zip(feet,clues,retreats,strict=True):
            if [x,y,z] not in [list(q) for q in row['candidate_feet']]:
                raise ValueError('not an exact authored field cell')
            ground=block.get((x,y-1,z))
            if ground not in FLOOR or any(block.get((x,y+i,z),'air') not in AIR for i in range(3)):
                raise ValueError('not a clear dry field reading')
            if proof.get(anchor)!=list(point):
                raise ValueError('retreat landmark differs from reviewed proof')
            route=retreat_route(block,(x,y,z),point)
            pads.append({'feet':(x,y,z),'floor':ground,'clue':clue,'route':dict(route,name=name)})
        profiles.append(dict(realm=realm,site=folder.replace('-',' '),species=row['pokemon_id'],
                             behavior=row['behavior'],pads=pads,job_sha256=row['sparse_job_sha256']))
    return profiles,report


def build(profiles, *, enhanced=False):
    out={}
    def js(k,v):
        out[k]=json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
    def fn(k,*lines):
        out[f'data/{NS}/function/{k}.mcfunction']='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def require(q):return 'execute unless '+q+' run return 0'
    def hear(t,color='aqua'):
        return 'tellraw @s '+json.dumps({'text':t,'color':color},ensure_ascii=False,separators=(',',':'))
    def scan(site, realm, behavior):
        return 'tellraw @s '+json.dumps([
            {'text':f'{site} · Lv {HUNT_LEVELS[realm]} scout · {behavior.title()} · ','color':'aqua'},
            {'text':'[Read tracks and retreat]','color':'gold','underlined':True,
             'clickEvent':{'action':'run_command','value':f'/trigger {P}read set 1'}}],
            ensure_ascii=False,separators=(',',':'))
    def setv(k,v,who='@s'):return f'scoreboard players set {who} {P}{k} {v}'

    dormancy=[setv('gate',0,'#armed'),f'scoreboard players reset * {P}read',f'scoreboard players reset * {P}hint',f'scoreboard players reset * {P}cool',f'scoreboard players reset * {P}seen']
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS canonical Field Signs (private, OFF)'}})
    for tag in ('load','tick'):
        js(f'data/minecraft/tags/function/{tag}.json',{'values':[f'{NS}:{tag}']})
    fn('load',*(f'scoreboard objectives add {P}{v} {t}' for v,t in (
        ('gate','dummy'),('read','trigger'),('cool','dummy'),('hint','dummy'),('seen','dummy'))),*dormancy)
    fn('operator/arm',require('score #armed owca_gate matches 1'),setv('gate',1,'#armed'),'return 1')
    fn('operator/disarm',*dormancy,'return 1')
    fn('world',require('score #armed owca_gate matches 1'),require(f'score #armed {P}gate matches 1'),
       require('dimension minecraft:overworld'),'return 1')
    admitted='gamemode=adventure,scores={owz_entry_safe=..0,owz_realm=1..3}'
    purge=(f'scoreboard players reset * {P}read',
           f'execute as @a[{admitted}] at @s run '+call('rearm')) if enhanced else (
           f'execute as @a[scores={{{P}read=..-1}}] run '+setv('read',0),
           f'execute as @a[scores={{{P}read=1..}}] run '+setv('read',0))
    fn('tick',require(f'score #armed {P}gate matches 1'),
       f'execute unless score #armed owca_gate matches 1 run return run {call("operator/disarm")}',
       f'scoreboard players remove @a[scores={{{P}cool=1..}}] {P}cool 1',
       f'execute as @a[{admitted}] at @s run '+call('dispatch'),*purge)
    paths=[]
    rearm=[]
    for info in profiles:
        realm=info['realm']; code=CODES[realm.title()]
        rank='owze_lvl' if code==1 else 'owrh_rank'
        advice=[hear(APPROACH[info['behavior']],'gray')] if enhanced else []
        local=(f'gamemode=adventure,tag=owxt.issued,tag={TOOL_ISSUED_TAGS[realm]},'
               f'scores={{owz_entry_safe=..0,owz_realm={code},{rank}=1..}}')
        local_scope=realm+'/admitted'
        grounded=(require('entity @s[nbt={DeathTime:0s,OnGround:1b}]'),) if enhanced else ()
        fn(local_scope,require(call('world')),require(f'entity @s[{local}]'),*grounded,
           'execute if entity @s[nbt={Health:0.0f}] run return 0','return 1')
        paths.append(f'execute if {call(local_scope)} run '+call('realm/'+realm))
        pairs=[]
        rearm_pairs=[]
        for i,pad in enumerate(info['pads'],1):
            base=f'{realm}/sign_{i}'
            x,y,z=pad['feet']; X=x+.5; Z=z+.5
            pairs.append(f'execute if {call(base+"/valid")} run return run {call(base+"/ready")}')
            fn(base+'/valid',require(f'entity @s[x={X},y={y},z={Z},distance=..1.15]'),
               require(f'loaded {x} {y} {z}'),require(f'block {x} {y-1} {z} minecraft:{pad["floor"]}'),
               *(require(f'block {x} {y+i} {z} minecraft:air') for i in range(3)),'return 1')
            hint=code*10+i
            if enhanced:
                # Match the previous physical sign before setting a new hint. A click queued
                # at one footprint cannot authorize a reading at a different footprint.
                ready=(f'execute if score @s {P}hint matches {hint} if score @s {P}read matches 1 if score @s {P}cool matches 1.. run '+
                          hear('Finish observing before taking another reading.','gray'),
                       f'execute if score @s {P}hint matches {hint} if score @s {P}read matches 1 unless score @s {P}cool matches 1.. run '+call(base+'/read'),
                       f'execute unless score @s {P}hint matches {hint} run '+scan(info['site'],realm,info['behavior']),
                       setv('hint',hint),'return 1')
                rearm_pairs.append(f'execute if score @s {P}hint matches {hint} if {call(base+"/valid")} run return run scoreboard players enable @s {P}read')
            else:
                ready=(f'execute unless score @s {P}hint matches {hint} run '+hear(f'{info["site"]} · Field Signs. /trigger {P}read'),
                       setv('hint',hint),f'scoreboard players enable @s {P}read',
                       f'execute if score @s {P}read matches 1.. if score @s {P}cool matches 1.. run '+
                           hear('Finish observing before taking another reading.','gray'),
                       f'execute if score @s {P}read matches 1.. unless score @s {P}cool matches 1.. run '+call(base+'/read'),
                       setv('read',0),'return 1')
            fn(base+'/ready',require(call(local_scope)),require(call(base+'/valid')),*ready)
            route_read=[]
            if 'route' in pad:
                route=pad['route']
                # Every witness is inspected only on an explicit sign read:
                # no loaded-chunk assumptions, ongoing particles or native mutations.
                chunk_pos={}
                for px,py,pz,material in route['witnesses']:
                    chunk_pos.setdefault((px//16,pz//16),(px,py,pz))
                fn(base+'/route_valid',
                   *(require(f'loaded {px} {py} {pz}') for px,py,pz in chunk_pos.values()),
                   *(require(f'block {px} {py} {pz} minecraft:{material}') for px,py,pz,material in route['witnesses']),
                   'return 1')
                chain=' → '.join(f'{px} {py} {pz}' for px,py,pz in route['checkpoints'])
                first=()
                if enhanced:
                    a,b=route['cells'][:2]
                    direction=COMPASS[(b[0]-a[0],b[2]-a[2])]
                    first=(hear(f'First dry step from the sign: {direction} · {b[0]} {b[1]} {b[2]}.','white'),)
                    if realm=='moltres':
                        first+=(hear('This ledge stays inside the habitat. It does not lead to the road.','gray'),)
                fn(base+'/route_show',
                   hear(f'Terrain guide to {route["name"]} · {route["steps"]} steps. These are checkpoints, not guaranteed safe ground.'),
                   *first,hear(chain,'white'),'return 1')
                fn(base+'/route',
                   f'execute if {call(base+"/route_valid")} run return run {call(base+"/route_show")}',
                   hear('Retreat not verified right now: a section is unloaded or changed.','yellow'))
                route_read=[call(base+'/route')]
            native=f'@e[type=cobblemon:pokemon,distance=..12,nbt={{Pokemon:{{Species:"{info["species"]}"}}}}]'
            species=info['species'].split(':',1)[1].capitalize()
            no_sighting='if score' if enhanced else 'unless score'
            no_sighting_value=0 if enhanced else 1
            busy=(
                f'execute if score @s {P}seen matches 0 positioned {X} {y} {Z} if function {NS}:{realm}/engaged run '+setv('seen',2),
                f'execute if score @s {P}seen matches 2 run '+hear(f'Nearby wild {species} already engaged in a battle. Wait or continue scouting.','gray'),
            ) if enhanced else ()
            fn(base+'/read',require(call(local_scope)),require(call(base+'/valid')),
               setv('cool',120),hear(pad['clue']),*advice,*route_read,setv('seen',0),
               f'execute positioned {X} {y} {Z} if function {NS}:{realm}/presence run '+setv('seen',1),
               f'execute if score @s {P}seen matches 1 run '+hear(f'Nearby wild {species} present. You may not have a clear view.','yellow'),
               *busy,
               f'execute {no_sighting} @s {P}seen matches {no_sighting_value} run '+hear(f'No free-roaming {species} detected nearby right now.','gray'),
               setv('seen',0),'return 1')
        fn('realm/'+realm,require(call(local_scope)),*pairs,setv('hint',0),'return 0')
        if enhanced:
            rearm.append(f'execute if {call(local_scope)} run '+call('rearm/'+realm))
            fn('rearm/'+realm,require(call(local_scope)),*rearm_pairs,'return 0')
        fn(realm+'/presence',f'execute as {native} if {call("eligible_specimen")} run return 1','return 0')
        if enhanced:
            fn(realm+'/engaged',f'execute as {native} if {call("wild_living")} if data entity @s BattleId run return 1','return 0')
    if enhanced:
        fn('rearm',require(call('world')),*rearm)
        fn('eligible_specimen',require(call('wild_living')),
           'execute if data entity @s BattleId run return 0','return 1')
        fn('wild_living',
           'execute if data entity @s PokemonOwnerId run return 0',
           'execute if data entity @s Pokemon.PokemonOriginalTrainer run return 0',
           'execute if entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"PLAYER"}}] run return 0',
           'execute if entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"NPC"}}] run return 0',
           require('entity @s[nbt={DeathTime:0s}]'),
           'execute if entity @s[nbt={Health:0.0f}] run return 0','return 1')
    else:
        fn('eligible_specimen',
           'execute if data entity @s PokemonOwnerId run return 0',
           'execute if data entity @s Pokemon.PokemonOriginalTrainer run return 0',
           'execute if entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"PLAYER"}}] run return 0',
           'execute if entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"NPC"}}] run return 0',
           'execute if data entity @s BattleId run return 0',
           'execute if entity @s[nbt={Health:0.0f}] run return 0','return 1')
    fn('dispatch',require(call('world')),require(f'entity @s[{admitted}]'),
       'execute if entity @s[nbt={Health:0.0f}] run return 0',*paths)
    return out



def parser_fixture(pack):
    """Parse identical command syntax on a stock registry, with no auto-run hooks."""
    fixture={k:v for k,v in pack.items() if not k.startswith('data/minecraft/tags/function/')}
    fixture['pack.mcmeta']='{"pack":{"pack_format":48,"description":"Parser fixture only; DO NOT INSTALL"}}'
    replaced=0
    for key,value in fixture.items():
        if key.endswith(('/presence.mcfunction','/engaged.mcfunction')):
            if value.count('type=cobblemon:pokemon')!=1:
                raise ValueError('unexpected native field selector')
            fixture[key]=value.replace('type=cobblemon:pokemon','type=minecraft:husk')
            replaced+=1
    if replaced!=(6 if any(key.endswith('/engaged.mcfunction') for key in pack) else 3):
        raise ValueError('parser fixture must cover the expected exact native selectors')
    return fixture


def main():
    parser=ArgumentParser(description=__doc__)
    for key in ('catalog','routes','hunts','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--parser-fixture',type=Path)
    parser.add_argument('--enhanced-private-preview',action='store_true')
    a=parser.parse_args()
    if a.enhanced_private_preview and not a.out.name.endswith('Field-Intel-OFF.zip'):
        raise ValueError('use a separate Field-Intel-OFF.zip; never replace the canonical pack')
    if a.out.exists():raise FileExistsError(a.out)
    if a.parser_fixture and (a.parser_fixture.exists() or a.parser_fixture==a.out or
                             not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip')):
        raise ValueError('fixture must use a new separate DO-NOT-INSTALL.zip path')
    profiles,source=verify(a.catalog,a.routes,a.hunts)
    pack=build(profiles,enhanced=a.enhanced_private_preview)
    pack['origins-field-signs-proof.json']=json.dumps({
        'schema':'origins/field-signs/1','default_off':True,'client_verified':False,'native_player_verified':False,
        'catalog_sha256':source['catalog_sha256'],'routes_sha256':source['routes_sha256'],'sites':profiles},
        ensure_ascii=False,indent=2)+'\n'
    export(pack,a.out)
    if a.parser_fixture:export(parser_fixture(pack),a.parser_fixture)
    print(f'{a.out.name}: {sha256(a.out.read_bytes()).hexdigest()}')


if __name__=='__main__':
    main()
