"""Compile a hand-authored ORIGINS slice into an isolated Minecraft Java 1.21.1 pack.

No legacy world-generator imports. Does not write to any Minecraft save.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Iterator
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from sanctuary_runtime import emit_realms, parse_realms, registry_report

NS = 'origins_zero'
SITE_ID = re.compile(r'[a-z0-9_][a-z0-9_-]{0,31}\Z')
BLOCK = re.compile(r'(?:minecraft:)?([a-z0-9_]+)(\[[a-z0-9_=,]+\])?\Z')
PACK_FORMAT = 48
AIR = {'minecraft:air', 'minecraft:cave_air', 'minecraft:void_air'}
SOIL = {'minecraft:grass_block', 'minecraft:podzol', 'minecraft:dirt_path', 'minecraft:mycelium'}
WATER = 'minecraft:water'
ALIASES = {'reeds': 'sugar_cane'}
ATTACHABLE = {'minecraft:lantern','minecraft:soul_lantern','minecraft:sugar_cane','minecraft:short_grass',
              'minecraft:tall_grass','minecraft:fern','minecraft:large_fern','minecraft:torch',
              'minecraft:wall_torch','minecraft:vine','minecraft:rail'}
SUPPORT_EXCEPTIONS = AIR | {WATER, 'minecraft:lava', 'minecraft:powder_snow'}
# Keep single-platform command volume bounded and within Java 1.21.1 coordinates.
# 320 x 608 admits first and second connected Articuno districts in one import.
# Bound the total footprint independently of the much smaller loaded windows.
MAX_COLUMNS = 194560
MAX_AXIS = 640
LOAD_BUDGET = 128
MIN_Y, MAX_Y = -64, 319

@dataclass(frozen=True)
class Plan:
    width: int
    depth: int
    base_y: int
    terrain: tuple
    overlays: dict
    spawn: tuple[int, int, int]
    sites: dict
    realms: object = None

def integer(n, name, low, high):
    if type(n) is not int or not low <= n <= high:
        raise ValueError(f'{name}: integer in [{low}..{high}] required, got {n!r}')
    return n

def block(value):
    if not isinstance(value, str) or (m := BLOCK.fullmatch(value)) is None:
        raise ValueError(f'Invalid vanilla block/state: {value!r}')
    return 'minecraft:' + ALIASES.get(m[1], m[1]) + (m[2] or '')

def read_plan(obj, *, include_return_deck=False) -> Plan:
    w = integer(obj['width'], 'width', 1, MAX_AXIS)
    d = integer(obj['depth'], 'depth', 1, MAX_AXIS)
    if w*d > MAX_COLUMNS:
        raise ValueError('Planning envelope too large')
    base = integer(obj['base_y'], 'base_y', MIN_Y, MAX_Y-2)
    grid = obj['terrain']
    if not isinstance(grid, list) or len(grid) != d:
        raise ValueError('terrain must have depth rows (z)')
    rows = []
    for z, row in enumerate(grid):
        if not isinstance(row, list) or len(row) != w:
            raise ValueError(f'terrain row {z} must have width columns (x)')
        normalized=[]
        for x, cell in enumerate(row):
            if not isinstance(cell, list) or len(cell) != 3:
                raise ValueError(f'terrain[{z}][{x}] must be [top, surface, waterY|null]')
            top=integer(cell[0],f'top at {x},{z}',base,MAX_Y-2)
            surface=block(cell[1])
            if surface.split('[')[0] in SUPPORT_EXCEPTIONS:
                raise ValueError(f'Invalid top surface at {x},{z}')
            water=cell[2]
            if water is not None:
                water=integer(water,f'water at {x},{z}',top+1,MAX_Y)
            normalized.append((top,surface,water))
        rows.append(tuple(normalized))
    overlays={}
    raw=obj.get('blocks',[])
    if not isinstance(raw,list):
        raise ValueError('blocks must be arrays [x,y,z,block]')
    if include_return_deck:
        deck=obj.get('return_deck',[])
        if not isinstance(deck,list):
            raise ValueError('return_deck must be an array of overlay block arrays')
        raw=[*raw,*deck]
    for item in raw:
        if not isinstance(item,list) or len(item)!=4:
            raise ValueError('blocks must be arrays [x,y,z,block]')
        x=integer(item[0],'block x',0,w-1)
        y=integer(item[1],'block y',base,MAX_Y)
        z=integer(item[2],'block z',0,d-1)
        key=(x,y,z)
        # The authored sequence is authoritative: a later edit may replace or carve an earlier one.
        overlays[key]=block(item[3])
    spawn=obj['spawn']
    if not isinstance(spawn,list) or len(spawn)!=2:
        raise ValueError('spawn must be [x,z], with optional integer spawn_y in its own key')
    x=integer(spawn[0],'spawn x',0,w-1)
    z=integer(spawn[1],'spawn z',0,d-1)
    y=integer(obj.get('spawn_y',rows[z][x][0]+1),'spawn y',base+1,MAX_Y-1)
    def final_at(h):
        top,surface,water=rows[z][x]
        return overlays.get((x,h,z), surface if h==top else 'minecraft:stone' if h<top
                            else WATER if water is not None and h<=water else 'minecraft:air')
    if final_at(y-1).split('[')[0] in SUPPORT_EXCEPTIONS or any(final_at(h) not in AIR for h in (y,y+1)):
        raise ValueError('Spawn needs a dry floor and two unobstructed blocks')
    sites=obj.get('sites',{})
    if not isinstance(sites,dict):
        raise ValueError('sites must be an object')
    for key,site in sites.items():
        if not SITE_ID.fullmatch(key) or not isinstance(site,dict):
            raise ValueError(f'Invalid site key or object: {key!r}')
        if not isinstance(site.get('name'),str) or not 1<=len(site['name'])<=72:
            raise ValueError(f'{key}: site name requires 1–72 characters')
        integer(site.get('x'),f'{key} x',0,w-1)
        integer(site.get('z'),f'{key} z',0,d-1)
        if 'feet_y' in site:
            integer(site['feet_y'],f'{key} feet_y',base+1,MAX_Y-1)
        if 'radius' in site:
            integer(site['radius'],f'{key} radius',2,32)
    def block_at(a,h,b):
        top,surface,water=rows[b][a]
        if (a,h,b) in overlays:return overlays[a,h,b]
        if h==top:return surface
        if h<top:return 'minecraft:dirt' if top-h<=2 and surface.split('[')[0] in SOIL else 'minecraft:stone'
        return WATER if water is not None and h<=water else 'minecraft:air'
    realms=parse_realms(obj.get('realms'),w,d,base,block_at)
    return Plan(w,d,base,tuple(rows),overlays,(x,y,z),sites,realms)

def bands(row, low, high) -> Iterator[tuple[int,int,tuple]]:
    x=low
    while x<=high:
        end=x
        while end<high and row[end+1]==row[x]:
            end+=1
        yield x,end,row[x]
        x=end+1

def place(x1,y1,z,x2,y2,material):
    if x1==x2 and y1==y2:
        return f'setblock {x1} {y1} {z} {material}'
    return f'fill {x1} {y1} {z} {x2} {y2} {z} {material}'

def chunk_geometry(plan: Plan):
    sparse=defaultdict(list)
    for (x,y,z),material in plan.overlays.items():
        sparse[x//16,z//16].append((x,y,z,material))
    for z0 in range(0,plan.depth,16):
        z1=min(z0+15,plan.depth-1)
        for x0 in range(0,plan.width,16):
            x1=min(x0+15,plan.width-1)
            ground=[]
            fluids=[]
            foliage=[]
            for z in range(z0,z1+1):
                for u,v,(top,surface,water) in bands(plan.terrain[z],x0,x1):
                    soil=surface.split('[')[0] in SOIL
                    stone_end=top-(3 if soil else 1)
                    if stone_end>=plan.base_y:
                        ground.append(place(u,plan.base_y,z,v,stone_end,'minecraft:stone'))
                    if soil and top-1>=plan.base_y:
                        ground.append(place(u,max(plan.base_y,top-2),z,v,top-1,'minecraft:dirt'))
                    ground.append(place(u,top,z,v,top,surface))
                    if water is not None:
                        fluids.append(place(u,top+1,z,v,water,WATER))
            # Deferred plants/lighting are placed after solids and carves, including support in adjacent chunks.
            for x,y,z,material in sorted(sparse[x0//16,z0//16],key=lambda r:(r[1],r[2],r[0])):
                foliage.append((material.split('[')[0] in ATTACHABLE,place(x,y,z,x,y,material)))
            yield x0,z0,ground,fluids,foliage

def make_preset():
    def noise(kind,preset,biomes):
        return {'type':kind,'generator':{'type':'minecraft:noise','settings':preset,'biome_source':biomes}}
    return {'dimensions':{
        'minecraft:overworld':{'type':'minecraft:overworld','generator':{'type':'minecraft:flat','settings':{
           'biome':'minecraft:the_void','features':False,'lakes':False,
           'layers':[{'height':1,'block':'minecraft:air'}],'structure_overrides':[]}}},
        'minecraft:the_nether':noise('minecraft:the_nether','minecraft:nether',
            {'type':'minecraft:multi_noise','preset':'minecraft:nether'}),
        'minecraft:the_end':noise('minecraft:the_end','minecraft:end',{'type':'minecraft:the_end'}),
    }}

def compile_pack(plan: Plan):
    records={}
    calls=set()
    def obj(path,value):
        records[path]=json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    def fn(name,lines):
        assert name not in calls,name
        calls.add(name)
        records[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    obj('pack.mcmeta',{'pack':{'pack_format':PACK_FORMAT,'description':'ORIGINS World Zero | authored slice importer'}})
    obj(f'data/{NS}/worldgen/world_preset/void.json',make_preset())
    obj('data/minecraft/tags/worldgen/world_preset/normal.json',{'values':[f'{NS}:void']})
    for tag in ('load','tick'):
        obj(f'data/minecraft/tags/function/{tag}.json',{'values':[f'{NS}:{tag}']})
    realm_load,realm_tick,realm_finish,realm_selector,realm_guide=emit_realms(fn,obj,NS,plan.realms)
    guide_scores='owz_enter=1..'+(',owz_realm=1..3' if realm_selector else '')
    fn('load',[
        'scoreboard objectives add owz_state dummy',
        'scoreboard objectives add owz_enter trigger',
        'scoreboard players add #build owz_state 0', *realm_load,
    ])
    x,y,z=plan.spawn
    fn('tick',[
        'execute unless score #build owz_state matches 2 run return 0',
        *realm_tick,
        'scoreboard players enable '+('@a[scores={owz_realm=1..3}]' if realm_selector else '@a')+' owz_enter',
        f'execute as @a[scores={{{guide_scores}}},gamemode=!spectator] at @s run function {NS}:player/guide',
        *(f'execute in minecraft:overworld positioned {site["x"]} {site.get("feet_y", plan.terrain[site["z"]][site["x"]][0]+1)} {site["z"]} '
          f'as @a[tag=!owz.site_{key},gamemode=!spectator,distance=..{site.get("radius",6)}{realm_selector}] at @s run function {NS}:site/{key}/enter'
          for key,site in sorted(plan.sites.items())),
    ])
    for key,site in sorted(plan.sites.items()):
        fn(f'site/{key}/enter',[
            f'tag @s add owz.site_{key}',
            'tellraw @s '+json.dumps({'text':site['name'],'color':'gold'},ensure_ascii=False),
            f'function {NS}:site/{key}/hook',
        ])
        fn(f'site/{key}/hook',['# Reserved for authored non-destructive gameplay integration.'])

    fn('player/guide',[
        'scoreboard players set @s owz_enter 0',
        'tellraw @s {"text":"ORIGINS World Zero · sector de prueba. Explora el terreno a pie.","color":"aqua"}',
        'tellraw @s '+json.dumps({'text':realm_guide or f'Punto de partida: {x} / {y} / {z}.'},ensure_ascii=False),
    ])
    fn('admin/build',[
        'execute if entity @a run return run tellraw @a {"text":"World Zero: instala desde la consola con todos los jugadores desconectados.","color":"red"}',
        'execute unless score #build owz_state matches 0 run return run tellraw @a {"text":"World Zero: construcción activa o ya instalada.","color":"yellow"}',
        f'function {NS}:build/start',
    ])
    chunks=list(chunk_geometry(plan))
    endx,endz=plan.width-1,plan.depth-1
    chunk_cols=(plan.width+15)//16
    rows_per_window=LOAD_BUDGET//chunk_cols
    per_window=rows_per_window*chunk_cols
    windows=[chunks[i:i+per_window] for i in range(0,len(chunks),per_window)]
    assert max(map(len,windows))<=LOAD_BUDGET
    phases=('preflight','build','liquid','overlay','detail','probe')
    ow='execute in minecraft:overworld '
    def schedule(target,ticks=1):
        return f'schedule function {NS}:{target} {ticks}t replace'
    def opening(phase,i):
        return f'window/{phase}/{i}'
    def first(phase,i):
        if phase=='preflight':
            return 'build/preflight' if i==0 else f'build/preflight/{i}'
        if phase=='probe':
            return f'build/probe/{i}'
        return f'{phase}/{i*per_window}'
    observations=[]
    fn('build/start',[
         'scoreboard players set #build owz_state 1',
         'scoreboard players set #probe_errors owz_state 0',
         schedule(opening('preflight',0)),
    ])
    for w,strip in enumerate(windows):
        z0=strip[0][1]
        z1=min(endz,strip[-1][1]+15)
        box=f'0 {z0} {endx} {z1}'
        assert ((endx//16)+1)*((z1-z0)//16+1)<=LOAD_BUDGET
        guarded={}
        for a,b,*_ in strip:
            for u,v in ((a,b),(min(a+15,endx),b),(a,min(b+15,endz)),(min(a+15,endx),min(b+15,endz))):
                guarded[(u,v)]=sorted({plan.base_y,plan.terrain[v][u][0],plan.terrain[v][u][0]+1})
        for index,phase in enumerate(phases):
            path=first(phase,w)
            next_path=opening(phase,w+1) if w+1<len(windows) else (
                opening(phases[index+1],0) if index+1<len(phases) else 'build/finish')
            close=[ow+f'run forceload remove {box}',schedule(next_path)]
            loaded=[ow+f'unless loaded {a} {plan.base_y} {b} run return run '+schedule(path,5) for a,b,*_ in strip]
            fn(opening(phase,w),[ow+f'run forceload add {box}',schedule(path,10)])
            if phase=='preflight':
                reject=f'function {NS}:build/reject/{w}'
                fn(path,[
                    f'execute if entity @a run return run {reject}',*loaded,
                    *(ow+f'unless block {a} {height} {b} minecraft:air run return run {reject}'
                      for (a,b),heights in sorted(guarded.items()) for height in heights),*close,
                ])
                fn(f'build/reject/{w}',[
                    ow+f'run forceload remove {box}',
                    'scoreboard players set #build owz_state 0',
                    'tellraw @a {"text":"World Zero: no se tocó el terreno. Usa un mundo void nuevo y desconecta a los jugadores.","color":"red"}',
                    'return 0',
                ])
                continue
            if phase=='probe':
                commands=[]
                for a,b,*_ in strip:
                    h,material,water=plan.terrain[b][a]
                    actual=plan.overlays.get((a,h,b),material)
                    if water is None and actual.split('[')[0] not in ATTACHABLE and actual not in AIR:
                        observations.append((a,h,b,actual))
                        commands.append(ow+f'unless block {a} {h} {b} {actual} run scoreboard players add #probe_errors owz_state 1')
                fn(path,[*loaded,*commands,*close])
                continue
            for j,(a,b,ground,fluids,sparse) in enumerate(strip):
                chunk_id=w*per_window+j
                target=f'{phase}/{chunk_id}'
                cmds=ground if phase=='build' else fluids if phase=='liquid' else [op for detail,op in sparse if detail==(phase=='detail')]
                then=[schedule(f'{phase}/{chunk_id+1}')] if j+1<len(strip) else close
                fn(target,[
                    ow+f'unless loaded {a} {plan.base_y} {b} run return run '+schedule(target,5),
                    *(ow+'run '+op for op in cmds),*then,
                ])
    fn('build/finish',[
        'execute if score #probe_errors owz_state matches 1.. run scoreboard players set #build owz_state 3',
        'execute if score #probe_errors owz_state matches 1.. run return run tellraw @a {"text":"World Zero: falló el verificador de superficies. No abras el servidor a jugadores.","color":"red"}',
        *(realm_finish or [ow+f'run setworldspawn {x} {y} {z}']),
        ow+'run gamerule spawnRadius 0',
        'scoreboard players set #build owz_state 2',
        'tellraw @a {"text":"World Zero listo.","color":"green"}',
    ])
    for content in records.values():
        for dep in re.findall(r'\bfunction '+NS+r':([a-z0-9/_-]+)',content):
            if dep not in calls:
                raise ValueError(f'Missing generated function: {dep}')
    return records,{'schema':'origins.world-zero.export.v1','pack_format':PACK_FORMAT,'spawn':plan.spawn,
        'chunk_count':len(chunks),'terrain_columns':plan.width*plan.depth,'overlay_blocks':len(plan.overlays),
        'functions':len(calls),'surface_probes':len(observations),'sites':plan.sites,
        'load_windows':len(windows),'max_forceload_chunks':max(map(len,windows)),'realms':registry_report(plan.realms)}

def export(input_path: Path, output_dir: Path, *, include_return_deck=False):
    plan=read_plan(json.loads(input_path.read_text(encoding='utf-8')),include_return_deck=include_return_deck)
    records,report=compile_pack(plan)
    output_dir.mkdir(parents=True,exist_ok=True)
    name='ORIGINS-World-Zero-1.21.1.zip'
    with ZipFile(output_dir/name,'w',compression=ZIP_DEFLATED,compresslevel=9) as zipfile:
        for path,value in sorted(records.items()):
            info=ZipInfo(path,date_time=(2026,1,1,0,0,0))
            zipfile.writestr(info,value.encode('utf-8'),compress_type=ZIP_DEFLATED,compresslevel=9)
    (output_dir/'world-zero-export.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return name,report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('authored_geometry',type=Path)
    parser.add_argument('--output-dir',required=True,type=Path)
    parser.add_argument('--include-return-deck',action='store_true',help='Include the optional authored return deck in a fresh variant')
    args=parser.parse_args()
    name,report=export(args.authored_geometry,args.output_dir,include_return_deck=args.include_return_deck)
    print(name,json.dumps({k:v for k,v in report.items() if k!='sites'},ensure_ascii=False))

if __name__=='__main__':
    main()
