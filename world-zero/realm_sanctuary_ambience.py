"""Optional observer-only sanctuary ambience driven by exact private geometry."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json

PREVIEW='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
NS='origins_private_sanctuary_ambience'
GATE='owza_gate'
QUIET='owza_quiet'
TRIGGER='owza_sound'
PERIOD=200
HOMES=(
    ('articuno',1,'Stillwing Sanctuary',(-1176,116,-502),'snowflake',
     'block.amethyst_block.chime','Frost rime passes through the shelter'),
    ('zapdos',2,'Stormlee Sanctuary',(672,79,290),'falling_water',
     'block.bamboo.break','Gutter drops and reed stalks mark the weather'),
    ('moltres',3,'Emberwell Sanctuary',(-896,104,673),'ash',
     'block.campfire.crackle','Soft ash rises at the stone court'),
)


def inspect(source):
    raw=source.read_bytes()
    if sha256(raw).hexdigest()!=PREVIEW:
        raise ValueError('Need exact reviewed six-region private waypoint source')
    from io import BytesIO
    with ZipFile(BytesIO(raw)) as z:
        table=json.loads(z.read('Region-Preview-Verification.json'))['waypoints']
    signed={(v['name'],v['realm'],tuple(v['feet'])) for v in table if v['category']=='sanctuary'}
    if signed!={(name,key,p) for key,_,name,p,*_ in HOMES}:
        raise ValueError('Unexpected signed sanctuary anchors')


def content(source):
    inspect(source)
    pack={}
    def js(path,data):pack[path]=json.dumps(data,sort_keys=True)+'\n'
    def call(f):return f'function {NS}:{f}'
    def fn(f,*commands):pack[f'data/{NS}/function/{f}.mcfunction']='\n'.join(commands)+'\n'
    def need(s):return 'execute unless '+s+' run return 0'
    def tell(s):return 'tellraw @s '+json.dumps({'text':s},ensure_ascii=False)
    gates=('score #armed owpa_gate matches 1','score #armed owca_gate matches 1')
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Exact private sanctuary ambience • OFF'}})
    js('origins-private-sanctuary-ambience.json',{'defaultOff':True,'geometryProof':PREVIEW,
       'emitterCount':3,'minimumPeriodTicks':PERIOD,'spawnsOrWeatherChanged':False,
       'experienceItemsStatsOrGateGrants':False,'writesOnlyOwnPrivatePreferences':True,
       'ecologicalRationale':{r:why for r,_,_,_,_,_,why in HOMES},
       'verifiedNativePlayback':False})
    for label in ('load','tick'):
        js(f'data/minecraft/tags/function/{label}.json',{'replace':False,'values':[f'{NS}:{label}']})
    fn('load',*(f'scoreboard objectives add {k} dummy' for k in (GATE,QUIET,'owza_seen')),
      f'scoreboard objectives add {TRIGGER} trigger',f'scoreboard players set #armed {GATE} 0',
      f'scoreboard players set #pulse {GATE} 0',f'scoreboard players reset * {TRIGGER}')
    fn('operator/arm',*map(need,gates),need('dimension minecraft:overworld'),
      *(need('function origins_canonical_arrival:pad/'+realm) for realm,*_ in HOMES),
      f'scoreboard players set #armed {GATE} 1',f'scoreboard players set #pulse {GATE} 0','return 1')
    fn('operator/disarm',f'scoreboard players set #armed {GATE} 0',
       f'scoreboard players set #pulse {GATE} 0',f'scoreboard players reset * {TRIGGER}','return 1')
    fn('scope',need(f'score #armed {GATE} matches 1'),*map(need,gates),need('dimension minecraft:overworld'),
       need('entity @s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s},scores={owz_entry_safe=0}]'),
       need('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
    fn('tick',need(f'score #armed {GATE} matches 1'),
       *(f'execute unless {gate} run return run '+call('operator/disarm') for gate in gates),
       f'scoreboard players add #pulse {GATE} 1',
       f'execute as @a at @s unless {call("scope")} run scoreboard players reset @s {TRIGGER}',
       f'execute as @a at @s if {call("scope")} unless {call("in/articuno")} unless {call("in/zapdos")} '
       f'unless {call("in/moltres")} run scoreboard players reset @s {TRIGGER}',
       *(f'execute as @a at @s if {call("scope")} if {call("in/"+realm)} run {call("profile/"+realm)}'
         for realm,*_ in HOMES),
       f'execute if score #pulse {GATE} matches {PERIOD}.. run scoreboard players set #pulse {GATE} 0')
    for realm,rid,_,(x,y,z),particle,sound,description in HOMES:
        # The emitter check is local to the intended selected home. It does
        # not affect movement, other worlds, unaffiliated starts or other realms.
        key=f'in/{realm}'
        fn(key,need(f'score @s owz_realm matches {rid}'),need(f'score @s owpa_home matches {rid}'),
           need(f'entity @s[x={x+.5:g},y={y:g},z={z+.5:g},distance=..13]'),
           need(f'loaded {x} {y} {z}'),need('function origins_canonical_arrival:pad/'+realm),'return 1')
        fn('profile/'+realm,need(call('scope')),need(call(key)),
           'execute unless score @s owza_seen matches 1 run '+tell(
               'Private sanctuary ambience: /trigger owza_sound set 1 to mute, set 2 to restore.'),
           'scoreboard players set @s owza_seen 1',
           f'execute if score @s {TRIGGER} matches 1 run scoreboard players set @s {QUIET} 1',
           f'execute if score @s {TRIGGER} matches 2 run scoreboard players set @s {QUIET} 0',
           f'scoreboard players set @s {TRIGGER} 0',f'scoreboard players enable @s {TRIGGER}',
           f'execute if score #pulse {GATE} matches {PERIOD} unless score @s {QUIET} matches 1 run {call("pulse/"+realm)}')
        fn('pulse/'+realm,need(call('scope')),need(call(key)),need(f'score #pulse {GATE} matches {PERIOD}'),
           f'execute if score @s {QUIET} matches 1 run return 0',
           f'particle minecraft:{particle} {x+.5:g} {y+1.1:g} {z+.5:g} 2.0 .55 2.0 .01 8 normal @s',
           f'playsound minecraft:{sound} ambient @s {x+.5:g} {y+1.1:g} {z+.5:g} .17 .85 0',
           'return 1')
    return pack


def export(source,out):
    pack=content(source)
    with ZipFile(out,'x') as z:
        for filename,commands in sorted(pack.items()):
            z.writestr(ZipInfo(filename,(2026,1,1,0,0,0)),commands,compress_type=ZIP_DEFLATED)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();export(a.source,a.output)
