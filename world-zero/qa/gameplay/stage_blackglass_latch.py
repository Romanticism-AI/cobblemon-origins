"""Exact private Blackglass Hoist route and pure mechanical OFF pack."""
import argparse
from collections import Counter
from functools import lru_cache
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_private_reviewed_six import decode,records,sha,dump
from galespine_lee_spall import chunk_key
from build_exploration_save import zip_item
from prepare import WORLD,prepare

SOURCE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
PROOF='7b070bfac69f031ba27451c3e00e6a31722465d952e7607261e43c4e3b866319'
MARKER='Blackglass-Hoist-Mechanical-Route.json'
PACK='ORIGINS-Blackglass-Hoist-Latch-OFF.zip'
NS='origins_blackglass_latch'
CLOSED=('owhl_gate','owhl_stage','owhl_slots','owhl_mass')
PORTS={
 'inspect':((-1208,101,2053),(-1207,101,2053),'Andesite Bearing Plate','andesite'),
 'slag':((-1223,96,2024),(-1224,96,2024),'Slag Sample · Mass 1','blackstone'),
 'tuff':((-1223,96,2024),(-1222,96,2024),'Tuff Sample · Mass 2','polished_tuff'),
 'weigh':((-1223,96,2024),(-1222,96,2025),'Balance Scale · Target 4','polished_tuff'),
 'release':((-1198,92,1991),(-1198,92,1990),'Cradle Inspection Latch','obsidian'),
}
STOPS={'old_west_approach':(-1187,111,2083),'old_west_contact':(-1204,102,2076),
       'west_mouth':(-1204,102,2075),'anchor_gallery':PORTS['inspect'][0],
       'counterweight':PORTS['weigh'][0],'hoist_cradle':PORTS['release'][0],
       'east_mouth':(-1175,101,2071),'old_east_contact':(-1175,101,2072)}

def need(ok,msg):
    if not ok:raise ValueError(msg)
def pin(path,d):
    need(path.is_file() and not path.is_symlink(),'exact input must be ordinary file')
    raw=path.read_bytes()
    need(sha(raw)==d,'unreviewed exact Blackglass input '+path.name)
    return raw
def pack(src):
    entries={}
    def fn(name,*lines):entries[f'data/{NS}/function/{name}.mcfunction']=('\n'.join(lines)+'\n').encode()
    def j(name,v):entries[name]=dump(v)
    def call(name):return NS+':'+name
    def caption(msg):return 'tellraw @s '+json.dumps({'text':msg,'color':'gold'},ensure_ascii=False)
    def status(msg):return 'return run '+caption(msg)
    armed='if score #armed owhl_gate matches 1 if score #armed owca_gate matches 1 if score #armed ocs_ctl matches 0'
    j('pack.mcmeta',{'pack':{'pack_format':48,'description':'OFF private Blackglass mechanical latch, no loot, damage or admission'}})
    for n in ('load','tick'):j(f'data/minecraft/tags/function/{n}.json',{'values':[call(n)]})
    fn('load',*(f'scoreboard objectives add {o} dummy' for o in CLOSED),'scoreboard players set #armed owhl_gate 0')
    fn('operator/arm','execute unless score #armed owca_gate matches 1 run return 0',
       'execute unless score #armed ocs_ctl matches 0 run return 0','scoreboard players set #armed owhl_gate 1','return 1')
    fn('operator/disarm','scoreboard players set #armed owhl_gate 0',
       'execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owhl_panel]','return 1')
    tick=[]
    for n,w in src.items():
        x,y,z=w['stance'];a,b,c=w['port']; tag='owhl_'+n
        sx,sz=x+.5,z+.5
        ax,az=a+.5,c+.5
        footing=' '.join(f'if block {i} {j} {k} minecraft:{m}' for i,j,k,m in w['witnesses'])
        tick.append(f'execute in minecraft:overworld {armed} if loaded {x} {y} {z} if loaded {a} {b} {c} '
                    f'{footing} positioned {sx} {y} {sz} if entity @a[gamemode=adventure,scores={{owz_realm=3}},distance=..12] '
                    f'positioned {ax} {b} {az} unless entity @e[type=minecraft:interaction,tag={tag},distance=..0.15] '
                    f'run summon minecraft:interaction ~ ~ ~ {{Tags:["owhl_panel","{tag}"],width:0.65f,height:1.35f,response:1b,'
                    'CustomName:'+json.dumps(json.dumps({'text':w['label']},ensure_ascii=False),ensure_ascii=False)+',CustomNameVisible:1b}')
        j(f'data/{NS}/advancement/{n}.json',{'criteria':{'press':{
            'trigger':'minecraft:player_interacted_with_entity',
            'conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},
            'rewards':{'function':call('press/'+n)}})
        fn('press/'+n,
          f'advancement revoke @s only {call(n)}',
          f'execute at @s if dimension minecraft:overworld {armed} if loaded {x} {y} {z} {footing} '
            f'positioned {sx} {y} {sz} if entity @s[type=minecraft:player,gamemode=adventure,distance=..0.62,nbt={{OnGround:1b}},scores={{owz_realm=3,owpa_home=3,owzp_lv=6..10}}] '
            f'positioned {ax} {b} {az} if entity @e[type=minecraft:interaction,tag={tag},distance=..0.15,limit=1] run function {call("event/"+n)}')
    fn('tick',*tick)
    fn('event/inspect','execute if score @s owhl_stage matches 3 run '+status('Latch already inspected and released.'),
       'execute if score @s owhl_stage matches 2 run '+status('Balance confirmed. Continue to the cradle.'),
       'execute if score @s owhl_stage matches 1 run '+status('Bearing already inspected.'),
       'scoreboard players set @s owhl_stage 1','scoreboard players set @s owhl_slots 0','scoreboard players set @s owhl_mass 0',
       caption('Bearing inspected. Take two samples to the scale.'))
    for n,amount in (('slag',1),('tuff',2)):
        fn('event/'+n,
           'execute unless score @s owhl_stage matches 1 run '+status('Inspect the bearing before loading samples.'),
           'execute if score @s owhl_slots matches 2.. run '+status('Basket full: weigh these two samples first.'),
           f'scoreboard players add @s owhl_mass {amount}', 'scoreboard players add @s owhl_slots 1',
           caption(f'Sample loaded: mass {amount}.'))
    fn('event/weigh',
       'execute unless score @s owhl_stage matches 1 run '+status('Inspect the bearing before weighing.'),
       'execute unless score @s owhl_slots matches 2 run '+status('Two samples required.'),
       'execute if score @s owhl_mass matches 4 run return run function '+call('accepted'),
       'scoreboard players set @s owhl_slots 0','scoreboard players set @s owhl_mass 0',
       caption('Balance rejected. The basket was cleared.'))
    fn('accepted','scoreboard players set @s owhl_slots 0','scoreboard players set @s owhl_mass 0',
       'scoreboard players set @s owhl_stage 2',caption('Balance confirmed. Continue to the cradle.'))
    fn('event/release',
       'execute if score @s owhl_stage matches 3 run '+status('Latch already released. Use the east inspection exit.'),
       'execute unless score @s owhl_stage matches 2 run '+status('Balance the two samples before release.'),
       'scoreboard players set @s owhl_stage 3',caption('Personal latch released. Follow the east inspection passage.'))
    out=io.BytesIO()
    with ZipFile(out,'w') as z:
        for name,raw in sorted(entries.items()):zip_item(z,name,raw)
    return out.getvalue()

def derive(archive,proof):
    pin(archive,SOURCE);p=json.loads(pin(proof,PROOF))
    with ZipFile(archive) as z:
        regions=json.loads(z.read('World-Region-SHA256.json'))['regions']
        pack_pins=json.loads(z.read('Trial-Verification.json'))['pack_sha256']
        level=sha(z.read(WORLD+'/level.dat'))
        cache={}
        @lru_cache(maxsize=48)
        def chunk(cx,cz):
            n=f'region/r.{cx//32}.{cz//32}.mca'
            if n not in cache:
                b=z.read(WORLD+'/'+n)
                need(sha(b)==regions[n],'corrupt exact Blackglass region')
                cache[n]=records(b)
            packet=cache[n].get(chunk_key(cx,cz))
            return decode(packet,cx,cz,n) if packet else {}
        def block(x,y,j):
            return chunk(x//16,j//16).get((x%16,y,j%16),'minecraft:air').removeprefix('minecraft:')
        out=p['main_route']
        back=p['room_return_spurs'][2][:-1]+p['return_route'][:p['return_route'].index(p['source_road_joins'][1])+1]
        need(len(out)==154 and len(back)==129 and tuple(out[0])==STOPS['old_west_approach'] and
             tuple(out[-1])==tuple(back[0])==STOPS['hoist_cradle'] and tuple(back[-1])==STOPS['old_east_contact'],
             'wrong campaign or alternate east egress')
        need(set(tuple(a) for a in out)&set(tuple(a) for a in back)=={STOPS['hoist_cradle']},'not truly separate egress')
        parsed=[]
        for path in (out,back):
            cells=[]
            seen=set()
            for i,(x,y,j) in enumerate(path):
                floor=block(x,y-1,j)
                need((x,y,j) not in seen and floor not in ('air','water','lava','magma_block') and
                     all(block(x,y+a,j)=='air' for a in (0,1)), 'missing exact dry native tread')
                seen.add((x,y,j))
                if i:
                    a,b,c=path[i-1]
                    need(max(abs(x-a),abs(j-c))==1 and abs(y-b)<=1 and
                         block(a,max(y,b)+1,c)==block(x,max(y,b)+1,j)=='air','invalid grounded edge or jump clearance')
                cells.append((x,y,j,floor))
            parsed.append(cells)
        covered=set(tuple(a) for path in (out,back) for a in path)
        need(set(STOPS.values())<=covered,'published room/old road not covered')
        ports={}
        for n,(stand,target,label,mat) in PORTS.items():
            x,y,j=stand;a,b,c=target
            need(stand in covered and target not in covered and max(abs(x-a),abs(j-c))==1 and y==b
                 and block(a,b-1,c)==mat and all(block(a,b+h,c)=='air' for h in (0,1)), f'bad native control placement: {n}')
            ports[n]=dict(stance=stand,port=target,label=label,witnesses=[
                (x,y-1,j,block(x,y-1,j)),(x,y,j,'air'),(x,y+1,j,'air'),(a,b-1,c,mat),(a,b,c,'air'),(a,b+1,c,'air')])
    addon=pack(ports)
    need(len(regions)==42 and len(pack_pins)==18 and 'ORIGINS-Field-Signs-OFF.zip' in pack_pins,'wrong runtime manifest')
    canonical={n:v for n,v in pack_pins.items() if n!='ORIGINS-Field-Signs-OFF.zip'}
    meta=dict(schema='origins/private-blackglass-latch-plan/1',source=SOURCE,dungeonProof=PROOF,sourceLevelSha=level,
              sourceRegions=regions,canonicalPacks=canonical,addonSha256=sha(addon),checkpointFeet=STOPS,
              stations=ports,out=parsed[0],back=parsed[1],nativeTested=False,cobblemonLoaded=False)
    return meta,addon

def stage(archive,proof,server_jar,output):
    meta,addon=derive(archive,proof)
    prepare(archive,output,server_jar)
    (output/MARKER).write_bytes(dump(meta))
    (output/WORLD/'datapacks'/PACK).write_bytes(addon)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','proof','server-jar','output'):p.add_argument('--'+n,type=Path,required=True)
    stage(**vars(p.parse_args()))
