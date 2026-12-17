"""Authored kingdom anchors and conservative vanilla Java 1.21.1 arrival rules."""
from dataclasses import dataclass
import json
from types import MappingProxyType

REALMS=('articuno','zapdos','moltres')
NEUTRAL=(-48,300,-48)
SAFE_FLOOR=frozenset('stone stone_bricks cracked_stone_bricks mossy_stone_bricks chiseled_stone_bricks '
 'cobblestone mossy_cobblestone smooth_stone andesite polished_andesite tuff polished_tuff tuff_bricks '
 'chiseled_tuff chiseled_tuff_bricks cobbled_deepslate deepslate_bricks deepslate_tiles blackstone '
 'polished_blackstone_bricks spruce_planks oak_planks dark_oak_planks dark_prismarine prismarine_bricks '
 'dirt grass_block coarse_dirt granite polished_granite diorite polished_diorite calcite snow_block '
 'smooth_basalt basalt'.split())
AIR=frozenset(('minecraft:air','minecraft:cave_air','minecraft:void_air'))

@dataclass(frozen=True)
class Sanctuary:
    kingdom: str
    code: int
    label: str
    anchor: tuple[int,int,int]
    yaw: int
    pitch: int
    floor: tuple[tuple[int,int,str],...]


def parse_realms(obj,width,depth,base_y,block_at):
    if obj is None: return None
    if not isinstance(obj,dict) or set(obj)!=set(REALMS):
        raise ValueError('realms explicitly requires Articuno, Zapdos and Moltres')
    result={}
    def bounded(value,low,high,label):
        if type(value) is not int or not low<=value<=high:
            raise ValueError(f'{label}: integer {low}..{high} required')
        return value
    for code,realm in enumerate(REALMS,1):
        data=obj[realm]
        if not isinstance(data,dict) or data.get('status') not in ('built','planned'):
            raise ValueError(f'{realm}: built or planned required')
        if data['status']=='planned':
            if set(data)!={'status'}:
                raise ValueError(f'{realm}: a planned realm must not provide an anchor or sanctuary')
            result[realm]=None
            continue
        anchor=data.get('anchor')
        label=data.get('sanctuary')
        if not isinstance(anchor,list) or len(anchor)!=3 or not isinstance(label,str) or not label.strip() or len(label)>72:
            raise ValueError(f'{realm}: a built sanctuary requires a name and anchor [x,feet_y,z]')
        x=bounded(anchor[0],1,width-2,f'{realm}.x')
        y=bounded(anchor[1],base_y+1,318,f'{realm}.feet_y')
        z=bounded(anchor[2],1,depth-2,f'{realm}.z')
        yaw=bounded(data.get('yaw',0),-180,180,f'{realm}.yaw')
        pitch=bounded(data.get('pitch',0),-90,90,f'{realm}.pitch')
        floor=[]
        for u in range(x-1,x+2):
            for v in range(z-1,z+2):
                material=block_at(u,y-1,v)
                if material.split('[')[0].removeprefix('minecraft:') not in SAFE_FLOOR:
                    raise ValueError(f'{realm}: unsupported/unsafe full-block pad at {u},{y-1},{v}: {material}')
                if any(block_at(u,y+i,v) not in AIR for i in (0,1)):
                    raise ValueError(f'{realm}: two clear blocks required at {u},{y},{v}')
                floor.append((u,v,material.split('[')[0]))
        result[realm]=Sanctuary(realm,code,label.strip(),(x,y,z),yaw,pitch,tuple(floor))
    if not any(result.values()):
        raise ValueError('sanctuary runtime requires at least one built kingdom')
    built=[s.anchor for s in result.values() if s is not None]
    if any(abs(x-u)<=2 and abs(y-h)<=2 and abs(z-v)<=2
           for i,(x,y,z) in enumerate(built) for u,h,v in built[i+1:]):
        raise ValueError('different built kingdoms cannot share an arrival pad')
    return MappingProxyType(result)


def registry_report(realms):
    if realms is None:return None
    return {realm:({'status':'planned'} if not s else
                    dict(status='built',sanctuary=s.label,anchor=s.anchor,yaw=s.yaw,pitch=s.pitch))
            for realm,s in realms.items()}


def emit_realms(fn,obj,ns,realms):
    """Returns extra load, tick, finishing and selector clauses; caller owns build gating."""
    if realms is None: return [],[],[], '', ''
    neutral=' '.join(map(str,NEUTRAL))
    ow='execute in minecraft:overworld '
    def chat(message,color='aqua'):
        return 'tellraw @s '+json.dumps({'text':message,'color':color},ensure_ascii=False,separators=(',',':'))
    load=['scoreboard objectives add owz_realm dummy',
          'scoreboard objectives add owz_realm_pick trigger',
          'scoreboard objectives add owz_realm_death deathCount',
          'scoreboard objectives add owz_realm_move dummy',
          'scoreboard objectives add owz_entry_safe dummy']
    tick=['scoreboard players add @a owz_entry_safe 0',f'execute as @a[tag=!owz.realm_initialized] run function {ns}:realm/init',
          'scoreboard players enable @a[scores={owz_realm=0}] owz_realm_pick',
          f'execute as @a[scores={{owz_realm_pick=1..}}] run function {ns}:realm/choose',
          'scoreboard players set @a[scores={owz_realm_pick=..-1}] owz_realm_pick 0',
          f'execute as @a[scores={{owz_realm=0,owz_realm_death=1..}}] unless entity @s[nbt={{Health:0.0f}}] run function {ns}:realm/unassigned_respawn',
          'execute as @a[scores={owz_realm=0},gamemode=!spectator] run gamemode spectator @s']
    finish=[ow+f'run setworldspawn {neutral}',ow+'run gamerule doMobSpawning false']
    fn('realm/init',[
       'scoreboard players add @s owz_realm 0',
       'tag @s add owz.realm_initialized',
       # Preserve assigned players' world position and mode on reload or score migration.
       'execute unless score @s owz_realm matches 0 run return 0',
       f'function {ns}:realm/neutral',
       f'function {ns}:realm/menu'])
    fn('realm/neutral',[
       'gamemode spectator @s',
       'scoreboard players set @s owz_entry_safe 0',
       ow+f'run spawnpoint @s {neutral} 0',
       ow+f'run teleport @s {neutral} 0 0'])
    fn('realm/unassigned_respawn',[
       f'function {ns}:realm/neutral',
       'scoreboard players set @s owz_realm_death 0',
       f'function {ns}:realm/menu'])
    menu=[{'text':'Elige tu reino. Tu primera zona jugable será su santuario.','color':'aqua'}]
    offers=[]
    for code,realm in enumerate(REALMS,1):
        s=realms[realm]
        btn={'text':f' [{realm.title()} · {s.label}]' if s else f' [{realm.title()} · no disponible]',
             'color':'aqua' if s else 'gray'}
        if s:
            btn['clickEvent']={'action':'run_command','value':f'/trigger owz_realm_pick set {code*10}'}
        menu.append(btn)
    fn('realm/menu',['tellraw @s '+json.dumps(menu,ensure_ascii=False,separators=(',',':'))])
    # Snapshot then zero the trigger. None of the internal functions are callable by ordinary players.
    # Avoid additional scoreboards by branching on the trigger and resetting inside each path.
    for code,realm in enumerate(REALMS,1):
        s=realms[realm]
        name=f'realm/{realm}'
        offers.append(f'execute if score @s owz_realm_pick matches {code*10} run return run function {ns}:{name}/pick')
        if not s:
            fn(f'{name}/pick',['scoreboard players set @s owz_realm_pick 0',
                  chat(f'{realm.title()} todavía no tiene un santuario abierto. Tu reino no se ha cambiado.','yellow'), 'return 0'])
            continue
        x,y,z=s.anchor
        obj('data/'+ns+'/tags/block/realm_air.json',{'values':sorted(AIR)})
        chunks=sorted({(a//16,b//16) for a,b,_ in s.floor})
        finish.extend(ow+f'run forceload add {cx*16} {cz*16}' for cx,cz in chunks)
        fn(f'{name}/safe',[
             *(ow+f'unless loaded {cx*16} {y} {cz*16} run return 0' for cx,cz in chunks),
             *(ow+f'unless block {a} {y-1} {b} {material} run return 0' for a,b,material in s.floor),
             *(ow+f'unless block {a} {y+i} {b} #{ns}:realm_air run return 0' for a,b,_ in s.floor for i in (0,1)),
             'return 1'])
        fn(f'{name}/travel',[
             'scoreboard players set @s owz_realm_move 0',
             f'execute unless function {ns}:{name}/safe run return 0',
             ow+f'store success score @s owz_realm_move run spawnpoint @s {x} {y} {z} {s.yaw}',
             'execute unless score @s owz_realm_move matches 1 run return 0',
             ow+f'store success score @s owz_realm_move run teleport @s {x+.5:g} {y} {z+.5:g} {s.yaw} {s.pitch}'])
        fn(f'{name}/pick',[
             'scoreboard players set @s owz_realm_pick 0',
             'execute unless score @s owz_realm matches 0 run return 0',
             f'function {ns}:{name}/travel',
             f'execute unless score @s owz_realm_move matches 1 run return run function {ns}:realm/failed_pick',
             f'scoreboard players set @s owz_realm {code}',
             'scoreboard players set @s owz_realm_death 0',
             'gamemode adventure @s',
             f'function {ns}:realm/arrived',
             chat(f'{realm.title()} · {s.label}'), 'return 1'])
        tick.append(f'execute as @a[scores={{owz_realm={code},owz_realm_death=1..}}] unless entity @s[nbt={{Health:0.0f}}] run function {ns}:{name}/respawn')
        fn(f'{name}/respawn',[
             f'execute unless score @s owz_realm matches {code} run return 0',
             f'function {ns}:{name}/travel',
             f'execute unless score @s owz_realm_move matches 1 run return run function {ns}:realm/blocked_respawn',
             'tag @s remove owz.realm_blocked',
             'scoreboard players set @s owz_realm_death 0',
             'gamemode adventure @s',
             f'function {ns}:realm/arrived'])
        tick.append(f'execute as @a[scores={{owz_realm={code},owz_entry_safe=1..}}] at @s run function {ns}:{name}/protect')
        fn(f'{name}/protect',[
             'execute unless dimension minecraft:overworld run return run scoreboard players set @s owz_entry_safe 0',
             f'execute positioned {x+.5:g} {y} {z+.5:g} unless entity @s[distance=..7,gamemode=adventure] run return run scoreboard players set @s owz_entry_safe 0',
             'effect give @s minecraft:resistance 1 4 true',
             'scoreboard players remove @s owz_entry_safe 1',
        ])
    fn('realm/arrived',['scoreboard players set @s owz_entry_safe 80','effect give @s minecraft:resistance 1 4 true'])
    fn('realm/choose',[
          f'execute unless score @s owz_realm matches 0 run return run function {ns}:realm/locked',
          *offers,'scoreboard players set @s owz_realm_pick 0',f'function {ns}:realm/menu'])
    fn('realm/locked',['scoreboard players set @s owz_realm_pick 0',chat('Tu reino ya está elegido.','yellow'), 'return 0'])
    fn('realm/failed_pick',[
         f'function {ns}:realm/neutral',
         chat('Tu santuario no está listo o no es seguro. No se eligió un reino; puedes reintentar.','red'), 'return 0'])
    fn('realm/blocked_respawn',[
         'execute if entity @s[tag=owz.realm_blocked] run return 0',
         'tag @s add owz.realm_blocked',
         f'function {ns}:realm/neutral',
         chat('Tu santuario no está disponible. Conservas tu reino; estás en espera, no en otro santuario.','red'), 'return 0'])
    return load,tick,finish,',scores={owz_realm=1..3}', 'El santuario de tu reino es tu punto de regreso al morir.'
