"""Disabled Meltwater cast signal; no spawns and no material rewards."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from realm_harvest import dry_reachable, geometry

N='origins_fishing_probe'
GATE='if score #build owz_state matches 2 if score #probe owrfish_gate matches 1'
REGISTRY_ID='F005'

def read_catalog(catalog):
    d=json.loads(catalog)
    if str(d['version']) not in ('0.22','v0.22'):raise ValueError('Use the agreed Stage II v0.22 catalogue')
    matches=[r for r in d['registry'] if r['id']==REGISTRY_ID and r['species']=='Psyduck' and r['approval']=='user_approved'
             and 'Water' in r['types'] and 'Articuno' in r['realms']]
    if len(matches)!=1:raise ValueError('No approved Articuno Psyduck record')
    return matches[0]

def bind(blob, geometry_bytes, catalog_bytes):
    if blob['schema']!='origins.fishing-probe.v1' or sha256(geometry_bytes).hexdigest()!=blob['geometry_sha256']:
        raise ValueError('The siting note does not match the exact authored geometry')
    record=read_catalog(catalog_bytes)
    if blob['catalog_sha256']!=sha256(catalog_bytes).hexdigest():raise ValueError('The approved catalogue digest changed')
    data=json.loads(geometry_bytes)
    x,y,z=blob['water']; a,b,c=blob['bank_feet']
    if abs(x-a)+abs(z-c)!=1 or b-y not in (0,1,2):raise ValueError('Water is not an accessible cast edge')
    at=geometry(data)
    if at(x,y,z)!='water' or at(x,y+1,z)!='air':raise ValueError('No real open water surface')
    dry_reachable(data,[(a,b,c)])
    district=blob['district']
    valid=blob['compose_report']
    if valid['schema']!='origins.world-zero.compose.v1':raise ValueError('Expected reviewed composition coordinates')
    matches=[d for d in valid['districts'] if d['id']==district and d['realm']=='articuno'
             and d['size']==[data['width'],data['depth']] and d['status'] in ('existing','preview')]
    if len(matches)!=1:raise ValueError('Index supplied to an incompatible district')
    entry=matches[0]
    if entry['status']=='preview' and entry.get('sha256')!=blob['geometry_sha256']:raise ValueError('Composition expects other geometry')
    ox,oz=entry['origin']
    if type(ox) is not int or type(oz) is not int:raise ValueError('Only integral offsets')
    result=(x+ox,y,z+oz),(a+ox,b,c+oz),record['species']
    if 'pith_source' not in blob:return result
    u,v,w=blob['pith_source']
    if at(u,v,w) not in {'reeds','sugar_cane'} or abs(x-u)+abs(z-w)>8:
        raise ValueError('No nearby authored reeds for optional pith collection')
    return (*result,(u+ox,v,w+oz))

def build(siting=None):
    f={}
    def fn(name,*commands):f[name]='\n'.join(commands)+'\n'
    fn('load','scoreboard objectives add owrfish_gate dummy','scoreboard players add #probe owrfish_gate 0',
       'scoreboard objectives add owrfish_seen dummy','scoreboard objectives add owrfish_cd dummy','scoreboard objectives add owrfish_hit dummy','scoreboard objectives add owrfish_stock dummy','scoreboard players add #pith owrfish_gate 0','scoreboard players add #pith owrfish_stock 0')
    if siting is None:
        fn('tick','return 0')
        return f
    (x,y,z),(a,b,c),species,*pith=siting
    center=f'{x+.5} {y+.7:g} {z+.5}'
    bank=f'x={a+.5},y={b},z={c+.5},distance=..4,gamemode=adventure,scores={{owz_realm=1}}'
    recycle=['execute if score #pith owrfish_stock matches 1.. run scoreboard players remove #pith owrfish_stock 1'] if pith else []
    fn('tick',*recycle,
       f'execute {GATE} run scoreboard players remove @a[scores={{owrfish_cd=1..}}] owrfish_cd 1',
       f'execute in minecraft:overworld {GATE} positioned {center} if loaded ~ ~ ~ if block {x} {y} {z} minecraft:water if entity @a[distance=..16,gamemode=adventure,scores={{owz_realm=1}}] run function {N}:spot')
    fn('spot','particle minecraft:bubble_column_up ~ ~-0.25 ~ .22 .08 .22 .015 2 normal @a[distance=..14]',
       f'execute as @e[type=minecraft:fishing_bobber,distance=..1.7] run function {N}:bobber')
    fn('bobber',
       f'execute store result score @s owrfish_hit run execute on owner if entity @s[{bank}] if items entity @s weapon.mainhand minecraft:fishing_rod run function {N}:signal',
       'execute if score @s owrfish_hit matches 1 run kill @s')
    harvest=[]
    if pith:
        ux,uy,uz=pith[0]
        harvest=[f'execute if score #pith owrfish_gate matches 1 if score #pith owrfish_stock matches 0 if block {ux} {uy} {uz} minecraft:sugar_cane run function {N}:pith']
        slots=[f'{kind}.{i}' for kind,n in [('inventory',27),('hotbar',9)] for i in range(n)]
        fn('pith','scoreboard players set @s owrfish_hit 0',
           *[f'execute unless items entity @s {k} * run scoreboard players set @s owrfish_hit 1' for k in slots],
           'execute unless score @s owrfish_hit matches 1 run return 0',
           "execute store success score @s owrfish_hit run give @s minecraft:wheat[custom_data={origins_seed:{key:\"river_pith\",quality:1}},custom_name='{\"text\":\"Meltwater Reed Pith\"}'] 1",
           'execute unless score @s owrfish_hit matches 1 run return 0',
           'scoreboard players set #pith owrfish_stock 600')
    fn('signal',
       'execute if score @s owrfish_cd matches 1.. run return 1',
       'scoreboard players set @s owrfish_cd 200','scoreboard players set @s owrfish_seen 1',*harvest,
       'title @s actionbar '+json.dumps({'text':f'{species} ripple observed · no catch','color':'aqua'}),
       'playsound minecraft:entity.fishing_bobber.splash player @s ~ ~ ~ .5 1.15',
       'return 1')
    return f

def main():
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--site',type=Path)
    p.add_argument('--terrain',type=Path)
    p.add_argument('--catalog',type=Path)
    p.add_argument('--pith',action='store_true',help='Compile the separately off, evidence-bounded plant byproduct path')
    a=p.parse_args()
    if any((a.site,a.terrain,a.catalog)) and not all((a.site,a.terrain,a.catalog)):p.error('Supply site, exact terrain and approved catalogue together.')
    if a.pith and not a.site:p.error('Pith requires real composed site evidence.')
    siting=bind(json.loads(a.site.read_text()),a.terrain.read_bytes(),a.catalog.read_bytes()) if a.site else None
    if a.pith and len(siting)!=4:p.error('The site has no authored reeds.')
    f=build(siting if a.pith or siting is None else siting[:3])
    with ZipFile(a.output,'w',ZIP_DEFLATED) as z:
        def write(name,data):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Stillwing · dormant Meltwater cast signal'}}))
        for tag in ('load','tick'):write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[N+':'+tag]}))
        for k,v in sorted(f.items()):write(f'data/{N}/function/{k}.mcfunction',v)
if __name__=='__main__':main()
