"""Build private canonical Field Signs: documented habitat readings, never spawn or award."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from continental_hunt import SEEDS, compile_inputs, read
from wildlife_bridge import AIR, CODES, FLOOR, export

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
    for row,seed,feet,clues in zip(report['sites'],SEEDS,PADS,CLUES,strict=True):
        folder,_,_,realm,*_=seed
        if row['realm']!=realm or row['site']!=folder:
            raise ValueError('field report and source disagree')
        block=materialize(json.loads(read(hunts/(folder+'-Sparse-Job.json'),row['sparse_job_sha256'])))
        pads=[]
        for (x,y,z),clue in zip(feet,clues,strict=True):
            if [x,y,z] not in [list(q) for q in row['candidate_feet']]:
                raise ValueError('not an exact authored field cell')
            ground=block.get((x,y-1,z))
            if ground not in FLOOR or any(block.get((x,y+i,z),'air') not in AIR for i in range(3)):
                raise ValueError('not a clear dry field reading')
            pads.append({'feet':(x,y,z),'floor':ground,'clue':clue})
        profiles.append(dict(realm=realm,site=folder.replace('-',' '),species=row['pokemon_id'],
                             behavior=row['behavior'],pads=pads,job_sha256=row['sparse_job_sha256']))
    return profiles,report


def build(profiles):
    out={}
    def js(k,v):
        out[k]=json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
    def fn(k,*lines):
        out[f'data/{NS}/function/{k}.mcfunction']='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def require(q):return 'execute unless '+q+' run return 0'
    def hear(t,color='aqua'):
        return 'tellraw @s '+json.dumps({'text':t,'color':color},ensure_ascii=False,separators=(',',':'))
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
    admitted='gamemode=adventure,tag=owze.issued,scores={owz_entry_safe=..0,owz_realm=1..3}'
    fn('tick',require(f'score #armed {P}gate matches 1'),
       f'execute unless score #armed owca_gate matches 1 run return run {call("operator/disarm")}',
       f'scoreboard players remove @a[scores={{{P}cool=1..}}] {P}cool 1',
       f'execute as @a[{admitted}] at @s run '+call('dispatch'),
       f'execute as @a[scores={{{P}read=..-1}}] run '+setv('read',0),
       f'execute as @a[scores={{{P}read=1..}}] run '+setv('read',0))
    paths=[]
    for info in profiles:
        realm=info['realm']; code=CODES[realm.title()]
        paths.append(f'execute if score @s owz_realm matches {code} run '+call('realm/'+realm))
        pairs=[]
        for i,pad in enumerate(info['pads'],1):
            base=f'{realm}/sign_{i}'
            x,y,z=pad['feet']; X=x+.5; Z=z+.5
            pairs.append(f'execute if {call(base+"/valid")} run return run {call(base+"/ready")}')
            fn(base+'/valid',require(f'entity @s[x={X},y={y},z={Z},distance=..1.15]'),
               require(f'loaded {x} {y} {z}'),require(f'block {x} {y-1} {z} minecraft:{pad["floor"]}'),
               *(require(f'block {x} {y+i} {z} minecraft:air') for i in range(3)),'return 1')
            hint=code*10+i
            fn(base+'/ready',
               f'execute unless score @s {P}hint matches {hint} run '+hear(f'{info["site"]} · Field Signs. /trigger {P}read'),
               setv('hint',hint),
               f'scoreboard players enable @s {P}read',
               f'execute if score @s {P}read matches 1.. if score @s {P}cool matches 1.. run '+
                    hear('Finish observing before taking another reading.','gray'),
               f'execute if score @s {P}read matches 1.. unless score @s {P}cool matches 1.. run '+call(base+'/read'),
               setv('read',0),'return 1')
            native=f'@e[type=cobblemon:pokemon,distance=..12,nbt={{Pokemon:{{Species:"{info["species"]}"}}}}]'
            species=info['species'].split(':',1)[1].capitalize()
            fn(base+'/read',require(call('world')),require(call(base+'/valid')),
               require(f'entity @s[{admitted}]'),require(f'score @s owz_realm matches {code}'),
               setv('cool',120),hear(pad['clue']),setv('seen',0),
               f'execute positioned {X} {y} {Z} if function {NS}:{realm}/presence run '+setv('seen',1),
               f'execute if score @s {P}seen matches 1 run '+hear(f'Nearby wild {species} present. You may not have a clear view.','yellow'),
               f'execute unless score @s {P}seen matches 1 run '+hear(f'No free-roaming {species} detected nearby right now.','gray'),
               setv('seen',0),'return 1')
        fn('realm/'+realm,*pairs,setv('hint',0),'return 0')
        fn(realm+'/presence',f'execute as {native} if {call("eligible_specimen")} run return 1','return 0')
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
        if key.endswith('/presence.mcfunction'):
            if value.count('type=cobblemon:pokemon')!=1:
                raise ValueError('unexpected native field selector')
            fixture[key]=value.replace('type=cobblemon:pokemon','type=minecraft:husk')
            replaced+=1
    if replaced!=3:
        raise ValueError('parser fixture must cover three exact native selectors')
    return fixture


def main():
    parser=ArgumentParser(description=__doc__)
    for key in ('catalog','routes','hunts','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--parser-fixture',type=Path)
    a=parser.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    if a.parser_fixture and (a.parser_fixture.exists() or a.parser_fixture==a.out or
                             not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip')):
        raise ValueError('fixture must use a new separate DO-NOT-INSTALL.zip path')
    profiles,source=verify(a.catalog,a.routes,a.hunts)
    pack=build(profiles)
    pack['origins-field-signs-proof.json']=json.dumps({
        'schema':'origins/field-signs/1','default_off':True,'client_verified':False,'native_player_verified':False,
        'catalog_sha256':source['catalog_sha256'],'routes_sha256':source['routes_sha256'],'sites':profiles},
        ensure_ascii=False,indent=2)+'\n'
    export(pack,a.out)
    if a.parser_fixture:export(parser_fixture(pack),a.parser_fixture)
    print(f'{a.out.name}: {sha256(a.out.read_bytes()).hexdigest()}')


if __name__=='__main__':
    main()
