"""Optional stack-first native Blackglass output, retaining exact legacy fallback."""
import argparse
from hashlib import sha256
from pathlib import Path
import re

from stormfern_usable_repair_reserve import bundle, js, need, read

STOCK='24b05644caff36b1b63fe0e12a32f6ffa5c3bb887f541e2eeb89d653238c2a92'
BEATS='010a77eb5a7490004026d346c2d53d8d657dae5014831bce8177638bd977668d'
NS='origins_canonical_blackglass'
P=f'data/{NS}/function/'
N=f'{NS}:stack_observation'
M=f'{NS}:add_one_blackglass'
PLACED='owxb_placed'
ATTEMPT='owbs_try'
COUNT='owbs_count'
AFTER='owbs_after'
OK='owbs_ok'
SLOTS=tuple((f'hotbar.{i}' if i<9 else f'inventory.{i-9}',i) for i in range(36))


def components(q):
    return ('{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:'
            f'{q},realm:3}}}},"minecraft:custom_model_data":423233,'
            f'"minecraft:custom_name":\'"Blackglass Copper Q{q}"\'}}')


def build(raw):
    pin=sha256(raw).hexdigest()
    need(pin in (STOCK,BEATS),'exact canonical Blackglass or Fresh Beats required')
    src=read(raw,pin)
    mod=f'data/{NS}/item_modifier/add_one_blackglass.json'
    need(mod not in src and all(obj.encode() not in src[P+'load.mcfunction']
                                for obj in (ATTEMPT,COUNT,AFTER,OK)),'stack authority collision')
    src[mod]=js({'function':'minecraft:set_count','count':1,'add':True})
    src[P+'load.mcfunction']+=''.join(f'scoreboard objectives add {obj} dummy\n'
                                      for obj in (ATTEMPT,COUNT,AFTER,OK)).encode()
    for q in (1,2,3):
        path=P+f'deliver/{q}.mcfunction'
        src_lines=src[path].decode().splitlines()
        need(len(src_lines)==36,'exact 36 empty slot fallback required')
        match=f'minecraft:raw_copper[custom_model_data=423233,custom_data={{origins_realm_harvest:{{realm:3,quality:{q},gather:1b}}}}]'
        loops=[]
        for slot,n in SLOTS:
            need(src_lines[n].startswith(f'execute if score @s {PLACED} matches 0 unless items entity @s {slot} * '
                  f'store success score @s {PLACED} run item replace entity @s {slot} with minecraft:raw_copper[')
                 and f'quality:{q}' in src_lines[n] and src_lines[n].endswith('] 1'),
                 'legacy fallback carrier, grade or output changed')
            fn=f'deliver_stack/{q}/{n}'
            loops.append(f'execute if score @s {ATTEMPT} matches 0 run function {NS}:{fn}')
            count=lambda score: f'execute store result score @s {score} if items entity @s {slot} {match}'
            src[P+fn+'.mcfunction']=('\n'.join([
                count(COUNT),
                f'execute unless score @s {COUNT} matches 1..63 run return 0',
                f'data remove storage {N} components',
                f'execute store success score @s {OK} run data modify storage {N} components set from entity @s Inventory[{{Slot:{n}b}}].components',
                f'execute unless score @s {OK} matches 1 run return 0',
                # /data modify ... set returns failure (success 0) for identical values.
                f'execute store success score @s {OK} run data modify storage {N} components set value {components(q)}',
                f'data remove storage {N} components',
                f'execute unless score @s {OK} matches 0 run return 0',
                f'scoreboard players set @s {ATTEMPT} 1',
                f'execute store success score @s {OK} run item modify entity @s {slot} {M}',
                f'execute unless score @s {OK} matches 1 run return 0',
                count(AFTER),
                f'scoreboard players add @s {COUNT} 1',
                f'execute unless score @s {AFTER} = @s {COUNT} run return 0',
                f'scoreboard players set @s {PLACED} 1',
                'return 1',
            ])+'\n').encode()
        # Never go to a second item transaction after an ambiguous mutation.
        src[path]=('\n'.join([
            f'execute unless score @s {PLACED} matches 0 run return 0',
            f'scoreboard players set @s {ATTEMPT} 0',
            *loops,
            f'execute if score @s {ATTEMPT} matches 1 run return 0',
            *src_lines,
        ])+'\n').encode()
    src['origins-blackglass-stack-delivery.json']=js({
        'schema':'origins/blackglass-stack-delivery/1','predecessorSha256':pin,'active':False,
        'inventorySlots':36,'maxStack':64,'exactSerializedComponents':True,
        'postcheckAddsOnlyOne':True,'emptySlotFallbackUnchanged':True,
        'wearGradeXpCooldownAndLeaseUnchanged':True})
    return bundle(src)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blackglass',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(); raw=build(a.blackglass.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(sha256(raw).hexdigest(),a.out)


if __name__=='__main__':main()
