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
MAX_COLUMNS = 65536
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

def integer(n, name, low, high):
    if type(n) is not int or not low <= n <= high:
        raise ValueError(f'{name}: integer in [{low}..{high}] required, got {n!r}')
    return n

def block(value):
    if not isinstance(value, str) or (m := BLOCK.fullmatch(value)) is None:
        raise ValueError(f'Invalid vanilla block/state: {value!r}')
    return 'minecraft:' + ALIASES.get(m[1], m[1]) + (m[2] or '')

def read_plan(obj, *, include_return_deck=False) -> Plan:
    w = integer(obj['width'], 'width', 1, 256)
    d = integer(obj['depth'], 'depth', 1, 256)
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
        if 'radius' in site:
            integer(site['radius'],f'{key} radius',2,32)
    return Plan(w,d,base,tuple(rows),overlays,(x,y,z),sites)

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
    fn('load',[
        'scoreboard objectives add owz_state dummy',
        'scoreboard objectives add owz_enter trigger',
        'scoreboard players add #build owz_state 0',
    ])
    x,y,z=plan.spawn
    fn('tick',[
        'execute unless score #build owz_state matches 2 run return 0',
        'scoreboard players enable @a owz_enter',
        f'execute as @a[scores={{owz_enter=1..}},gamemode=!spectator] at @s run function {NS}:player/guide',
        *(f'execute in minecraft:overworld positioned {site["x"]} {plan.terrain[site["z"]][site["x"]][0]+1} {site["z"]} '
          f'as @a[tag=!owz.site_{key},gamemode=!spectator,distance=..{site.get("radius",6)}] at @s run function {NS}:site/{key}/enter'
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
        'tellraw @s '+json.dumps({'text':f'Punto de partida: {x} / {y} / {z}.'},ensure_ascii=False),
    ])
    originx,originz=0,0
    endx,endz=plan.width-1,plan.depth-1
    fn('admin/build',[
         'execute if entity @a run return run tellraw @a {"text":"World Zero: instala desde la consola con todos los jugadores desconectados.","color":"red"}',
         'execute in minecraft:overworld unless score #build owz_state matches 0 run return run tellraw @a {"text":"World Zero: construcción activa o ya instalada.","color":"yellow"}',
         f'execute in minecraft:overworld run function {NS}:build/start',
    ])
    fn('build/start',[
         'scoreboard players set #build owz_state 1',
         f'forceload add {originx} {originz} {endx} {endz}',
         f'schedule function {NS}:build/preflight 20t replace',
    ])
    chunks=list(chunk_geometry(plan))
    guarded_columns=set()
    for x0,z0,*_ in chunks:
        x1,z1=min(x0+15,endx),min(z0+15,endz)
        guarded_columns.update(((x0,z0),(x1,z0),(x0,z1),(x1,z1)))
    def abort(reason):
        return f'function {NS}:build/reject/{reason}'
    fn('build/preflight',[
        f'execute if entity @a run return run {abort("occupied")}',
        *(f'execute in minecraft:overworld unless loaded {x0} {plan.base_y} {z0} run return run schedule function {NS}:build/preflight 5t replace'
          for x0,z0,*_ in chunks),
        # Check old terrain at base + authored surface and head layer on every chunk's corners.
        *(f'execute in minecraft:overworld unless block {a} {height} {b} minecraft:air run return run {abort("terrain")}'
          for a,b in sorted(guarded_columns)
          for height in sorted({plan.base_y,plan.terrain[b][a][0],plan.terrain[b][a][0]+1})),
        f'schedule function {NS}:build/0 1t replace',
    ])
    fn('build/reject/terrain',[f'function {NS}:build/reject','tellraw @a {"text":"World Zero: superficie de otro mapa detectada.","color":"red"}'])
    fn('build/reject/occupied',[f'function {NS}:build/reject','tellraw @a {"text":"World Zero: alguien entró antes de construir. No se tocó el terreno.","color":"red"}'])
    fn('build/reject',[
        f'execute in minecraft:overworld run forceload remove {originx} {originz} {endx} {endz}',
        'scoreboard players set #build owz_state 0',
        'tellraw @a {"text":"World Zero: no se tocó el terreno. Usa un mundo void nuevo.","color":"red"}',
    ])
    # Install terrain for every chunk, then water, then sparse edits including air carves.
    # All invocations re-anchor dimension explicitly after scheduling.
    for pass_name in ('build','liquid','overlay','detail'):
        for i,(x0,z0,ground,fluids,sparse) in enumerate(chunks):
            cmds=ground if pass_name=='build' else fluids if pass_name=='liquid' else [op for detail,op in sparse if detail==(pass_name=='detail')]
            successor=(f'{pass_name}/{i+1}' if i+1<len(chunks) else
                       {'build':'liquid/0','liquid':'overlay/0','overlay':'detail/0','detail':'build/finish'}[pass_name])
            fn(f'{pass_name}/{i}',[
                f'execute in minecraft:overworld unless loaded {x0} {plan.base_y} {z0} run return run schedule function {NS}:{pass_name}/{i} 5t replace',
                *('execute in minecraft:overworld run '+op for op in cmds),
                f'schedule function {NS}:{successor} 1t replace',
            ])
    observations=[]
    for x0,z0,*_ in chunks:
        top,surface,water=plan.terrain[z0][x0]
        actual=plan.overlays.get((x0,top,z0),surface)
        if water is None and actual.split('[')[0] not in ATTACHABLE and actual not in AIR:
            observations.append((x0,top,z0,actual))
    fn('build/probe',[
        f'execute in minecraft:overworld unless block {xx} {yy} {zz} {material} run scoreboard players add #probe_errors owz_state 1'
        for xx,yy,zz,material in observations
    ] or ['# No unambiguous dry-surface probe.'])
    fn('build/finish',[
        'scoreboard players set #probe_errors owz_state 0',
        f'function {NS}:build/probe',
        f'execute in minecraft:overworld run forceload remove {originx} {originz} {endx} {endz}',
        'execute if score #probe_errors owz_state matches 1.. run scoreboard players set #build owz_state 3',
        'execute if score #probe_errors owz_state matches 1.. run return run tellraw @a {"text":"World Zero: falló el verificador de superficies. No abras el servidor a jugadores.","color":"red"}',
        f'execute in minecraft:overworld run setworldspawn {x} {y} {z}',
        'execute in minecraft:overworld run gamerule spawnRadius 0',
        'scoreboard players set #build owz_state 2',
        'tellraw @a {"text":"World Zero listo. /trigger owz_enter muestra la guía.","color":"green"}',
    ])
    for content in records.values():
        for dep in re.findall(r'\bfunction '+NS+r':([a-z0-9/]+)',content):
            if dep not in calls:
                raise ValueError(f'Missing generated function: {dep}')
    return records,{'schema':'origins.world-zero.export.v1','pack_format':PACK_FORMAT,'spawn':plan.spawn,
        'chunk_count':len(chunks),'terrain_columns':plan.width*plan.depth,'overlay_blocks':len(plan.overlays),
        'functions':len(calls),'surface_probes':len(observations),'sites':plan.sites}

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
