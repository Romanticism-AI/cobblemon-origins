"""OFF-only Pidgey Quick Attack on the exact private Frostpine practice target."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from build_party_bond import catalogue, write_zip

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from combat.canonical_drills import AIR,FLOOR,TARGET,verify  # noqa: E402

NS="origins_pidgey_quick_practice"
DUMMY_NBT='NoAI:1b,Health:20.0f,DeathLootTable:"minecraft:empty"'
DUMMY=(f'@e[type=minecraft:husk,tag=owad.frostpine_dummy,tag=owbq.dummy,'
       f'x={TARGET[0]+.5},y={TARGET[1]},z={TARGET[2]+.5},distance=..0.22,nbt={{{DUMMY_NBT}}}]')
DUMMY_ONE=DUMMY[:-1]+',limit=1]'
LANE='x=-1296,y=105,z=-451,dx=2,dy=2,dz=5'
START='@s[x=-1294.5,y=105,z=-449.5,distance=..0.25,y_rotation=-9..9]'


def witnesses(blocks):
    exact={}
    for x in range(-1296,-1293):
        for z in range(-451,-445):
            material=blocks.get((x,104,z))
            if material not in FLOOR:
                raise ValueError("private practice has no exact swept floor")
            exact[x,104,z]=material
            for y in (105,106,107):
                if blocks.get((x,y,z),"air") not in AIR:
                    raise ValueError("private practice has obstructed headroom")
                exact[x,y,z]="air"
    return exact


def build(blocks):
    files={"pack.mcmeta":json.dumps({"pack":{"pack_format":48,"description":"Private owner-bound Pidgey Quick Attack practice OFF"}})}
    def fn(name,*cmds):files[f"data/{NS}/function/{name}.mcfunction"]="\n".join(cmds)+"\n"
    def use(name):return f"function {NS}:{name}"
    def guard(s):return f"execute unless {s} run return 0"
    def say(text):return "tellraw @s "+json.dumps({"text":text,"color":"aqua"})
    for hook in ("load","tick"):
        files[f"data/minecraft/tags/function/{hook}.json"]=json.dumps({"values":[f"{NS}:{hook}"]})
    off=("scoreboard players set #armed owbq_gate 0","scoreboard players reset * owbq_use",
         "tag @a remove owbq.request","tag @a remove owbq.native_cast")
    fn("load",*(f"scoreboard objectives add owbq_{n} {t}" for n,t in (
        ("gate","dummy"),("cool","dummy"),("count","dummy"),("hit","dummy"),("use","trigger"))),*off)
    fn("operator/disarm",*off,"return 1")
    gates=[guard("score #armed owbo_gate matches 1"),guard("score #armed owca_gate matches 1"),
           guard("score #armed owpa_gate matches 1"),
           "execute if score #pilot owhe_gate matches 1.. run return 0",
           "execute if score #private owzw_on matches 1.. run return 0",
           "execute if score #armed owad_gate matches 1.. run return 0"]
    fn("operator/arm",*gates,f"execute in minecraft:overworld unless {use('geometry')} run return 0",
       "scoreboard players set #armed owbq_gate 1","return 1")
    fn("geometry",guard("dimension minecraft:overworld"),
       *(command for (x,y,z),b in sorted(witnesses(blocks).items()) for command in
         (guard(f"loaded {x} {y} {z}"),guard(f"block {x} {y} {z} minecraft:{b}"))),"return 1")
    fn("scope",guard("score #armed owbq_gate matches 1"),*gates,
       guard("function origins_canonical_class:eligible/starter_slot_1"),
       guard("entity @s[tag=owbo.tester,tag=owbq.practice,scores={owz_realm=1,owzp_class=3,owzp_lv=2..10}]"),
       guard("entity "+START),"return 1")
    fn("tick","scoreboard players remove @a[scores={owbq_cool=1..}] owbq_cool 1",
       f"execute as @a[tag=owbo.tester,tag=owbq.practice] at @s if {use('scope')} run {use('player')}",
       "scoreboard players reset @a[scores={owbq_use=1..}] owbq_use",
       "scoreboard players reset @a[scores={owbq_use=..-1}] owbq_use")
    fn("player","scoreboard players enable @s owbq_use",
       "execute if score @s owbq_use matches 1 run tag @s add owbq.request")
    fn("cast",guard("entity @s[tag=owbq.native_cast]"),guard(use("scope")),guard(use("geometry")),
       "scoreboard players add @s owbq_cool 0",guard("score @s owbq_cool matches 0"),
       f"execute store result score @s owbq_count if entity {DUMMY}",guard("score @s owbq_count matches 1"),
       f"execute store result score @s owbq_count if entity @e[{LANE}]",
       guard("score @s owbq_count matches 2"), # caster + exactly the inert dummy; no bystanders.
       "execute store success score @s owbq_hit run teleport @s -1294.5 105 -447.5",
       guard("score @s owbq_hit matches 1"),
       "scoreboard players set @s owbq_cool 160",
       f"execute store success score @s owbq_hit run damage {DUMMY_ONE} 4 minecraft:generic",
       "execute if score @s owbq_hit matches 1 run "+say("Quick Attack practice: confirmed hit."),
       "execute unless score @s owbq_hit matches 1 run "+say("Quick Attack practice: no registered damage; cooldown active."),
       "return 1")
    return files


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for name in ("catalog","proof","job","out"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args()
    catalogue(a.catalog)
    write_zip(a.out,build(verify(a.proof,a.job)))
