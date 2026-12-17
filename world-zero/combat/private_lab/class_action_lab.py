"""Generate a non-distributed vanilla fixture; never arm it automatically."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

NS='origins_class_lab'
CLASS_IDS=dict(Warrior=1,Rogue=2,Hunter=3,Mage=4,Priest=5,Guardian=6)
# Historical base-class directions, not approval of the numbers below.
# Guardian has no legacy role-table entry; Ward is a fixture only.
ACTIONS={
 'Warrior':('Front Guard Drill',180,'roles.tsv#guard'),
 'Rogue':('Incision Drill',180,'roles.tsv#cut'),
 'Hunter':('Aim Drill',180,'roles.tsv#shot'),
 'Mage':('Burst Drill',180,'roles.tsv#burst'),
 'Priest':('Sanctuary Drill',180,'roles.tsv#sanctuary'),
 'Guardian':('Ward Drill',200,'fixture_only'),
}
MENTIONS=('owz_state','owz_realm','owz_entry_safe','owzp_class','owzp_lv')

def compile_lab(spec):
    if spec.get('private_only') is not True or spec.get('dimension')!='minecraft:overworld':
        raise ValueError('explicit private overworld required')
    x,y,z=spec['origin']
    if not all(type(v) is int for v in (x,y,z)) or min(x,z)<1024 or not 64<=y<=302:
        raise ValueError('lab origin must be outside all currently authored terrain')
    X,X2=x+14,x+34
    Z,Z2=z+14,z+34
    area=f'x={X},y={y},z={Z},dx={X2-X},dy=3,dz={Z2-Z}'
    player=f'@s[{area},tag=owzca.participant,gamemode=adventure,scores={{owz_realm=1,owz_entry_safe=..0,owzp_class=1..6,owzp_lv=1..}}]'
    target='@e[type=minecraft:husk,tag=owzca.dummy,distance=..0.62,sort=nearest,limit=1]'
    rec={}
    def put(k,obj):rec[k]=json.dumps(obj,separators=(',',':'))
    def fn(n,*commands):rec[f'data/{NS}/function/{n}.mcfunction']='\n'.join(commands)+'\n'
    def call(n):return f'function {NS}:{n}'
    def text(t):return 'tellraw @s '+json.dumps({'text':t,'color':'aqua'},separators=(',',':'))
    def lock(p,msg):
        # Explicit failure, even under return run.
        return [f'execute unless {p} run '+text(msg), f'execute unless {p} run return 0']
    put('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS · private class action fixtures, OFF by default'}})
    for k in ('load','tick'):put(f'data/minecraft/tags/function/{k}.json',{'replace':False,'values':[NS+':'+k]})
    fn('load',*[f'scoreboard objectives add {n} {k}' for n,k in (
        ('owzca_on','dummy'),('owzca_use','trigger'),('owzca_cd','dummy'),('owzca_steps','dummy'),
        ('owzca_hit','dummy'),('owzca_type','dummy'),('owzca_power','dummy'),('owzca_safe','dummy'),('owzca_busy','dummy'))],
        'scoreboard players set #private owzca_on 0',
        'scoreboard players reset * owzca_use',
        'scoreboard players reset * owzca_busy')
    fn('tick','execute unless score #build owz_state matches 2 run return 0',
        'execute unless score #private owzca_on matches 1 run return 0',
        'execute as @a[tag=owzca.participant] at @s unless dimension minecraft:overworld run scoreboard players set @s owzca_use 0',
        'execute as @a[tag=owzca.participant] at @s if dimension minecraft:overworld unless entity '+player+' run scoreboard players set @s owzca_use 0',
        'execute as @a[tag=owzca.participant] at @s if dimension minecraft:overworld if entity '+player+' run '+call('player'))
    fn('player','scoreboard players add @s owzca_cd 0','execute if score @s owzca_cd matches 1.. run scoreboard players remove @s owzca_cd 1',
        'scoreboard players enable @s owzca_use',
        'execute if score @s owzca_use matches 1 run '+call('action'),
        'scoreboard players set @s owzca_use 0')
    common=[*lock('score #private owzca_on matches 1','Private class lab disabled.'),
            *lock('entity '+player,'Articuno class-lab admission, level and landing safety required.'),
            *lock('score @s owzca_cd matches 0','Wait for the action cooldown.'),
            'execute unless dimension minecraft:overworld run return 0',
            'execute unless loaded ~ ~ ~ run return 0',
            'execute if block ~ ~-1 ~ minecraft:air run return 0',
            'execute unless block ~ ~ ~ minecraft:air run return 0',
            'execute unless block ~ ~1 ~ minecraft:air run return 0']
    fn('action','execute unless score #build owz_state matches 2 run return 0',*common,
        'scoreboard players set @s owzca_busy 1',
        *[f'execute if score @s owzp_class matches {id} run '+call('role/'+role.lower())
            for role,id in CLASS_IDS.items()],
        'scoreboard players set @s owzca_busy 0')
    running=[
        'execute unless score #build owz_state matches 2 run return 0',
        'execute unless score #private owzca_on matches 1 run return 0',
        'execute unless score @s owzca_busy matches 1 run return 0',
        'execute unless dimension minecraft:overworld run return 0',
        'execute positioned as @s unless entity '+player+' run return 0']
    def role_scope(role):
        return [*running, f'execute unless score @s owzp_class matches {CLASS_IDS[role]} run return 0']
    def begin(label,ticks):return [f'scoreboard players set @s owzca_cd {ticks}',text(label+' · private fixture')]
    def ray(power=3,range_q=10,minimum_q=0):
        return ['scoreboard players set @s owzca_hit 0',f'scoreboard players set @s owzca_type {minimum_q}',
          f'scoreboard players set @s owzca_steps {range_q+1}',f'scoreboard players set @s owzca_power {power}',
          'execute anchored eyes positioned ^ ^ ^0.5 anchored feet run '+call('trace')]
    fn('trace',*running,'execute unless loaded ~ ~ ~ run return 0',
        'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
        'execute if entity '+target+' run return run '+call('try_hit'),
        'execute if score @s owzca_type matches 1.. run scoreboard players remove @s owzca_type 1',
        'scoreboard players remove @s owzca_steps 1',
        'execute if score @s owzca_steps matches 1.. positioned ^ ^ ^0.5 run '+call('trace'))
    fn('try_hit',*running,
        # First select from the ray point, then make the selected entity validate its
        # absolute arena box. Coordinate selectors used directly on a ray would change its origin.
        'scoreboard players set @s owzca_safe 0',
        f'execute store success score @s owzca_safe as {target} if entity @s[{area}]',
        'execute unless score @s owzca_safe matches 1 run return 0',
        'execute if score @s owzca_type matches 1.. run return run '+text('Dummy is too close for Aim Drill.'),
        *[f'execute if score @s owzca_power matches {v} store success score @s owzca_hit run damage {target} {v} minecraft:player_attack by @s' for v in (2,3,4)])
    fn('role/warrior',*role_scope('Warrior'),*begin(*ACTIONS['Warrior'][:2]),'effect give @s minecraft:resistance 2 0 true',*ray(3,5))
    fn('role/rogue',*role_scope('Rogue'),*begin(*ACTIONS['Rogue'][:2]),*ray(2,5),
       'execute if score @s owzca_hit matches 1 run effect give @s minecraft:speed 2 0 true')
    fn('role/hunter',*role_scope('Hunter'),*begin(*ACTIONS['Hunter'][:2]),*ray(4,23,13))
    fn('role/mage',*role_scope('Mage'),*begin(*ACTIONS['Mage'][:2]),*ray(3,17),
       'execute if score @s owzca_hit matches 1 run particle minecraft:enchant ~ ~1 ~ 0.1 0.3 0.1 0.1 8 normal @s')
    fn('role/priest',*role_scope('Priest'),*begin(*ACTIONS['Priest'][:2]),'effect give @s minecraft:regeneration 3 0 true')
    fn('role/guardian',*role_scope('Guardian'),*begin(*ACTIONS['Guardian'][:2]),'effect give @s minecraft:absorption 4 0 true')
    fn('arm_private', 'scoreboard players set #private owzca_on 1',
        'tellraw @a {"text":"ORIGINS private class lab armed by operator","color":"yellow"}')
    fn('disarm_private','scoreboard players set #private owzca_on 0',
        'scoreboard players reset * owzca_use',
        'scoreboard players reset * owzca_busy')
    return rec

def export(spec, out):
    files=compile_lab(spec)
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):
            info=ZipInfo(k,date_time=(2026,1,1,0,0,0))
            z.writestr(info,v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return hashlib.sha256(out.read_bytes()).hexdigest()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();print(export(json.loads(a.manifest.read_text()),a.out),a.out)

