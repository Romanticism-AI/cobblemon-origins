"""Exact private Frostpine Field Reserve. No new item, XP or terrain writes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"qa"/"gameplay"))
from frostpine_foraging_walk_plan import HOSTED, plan

NS = "origins_private_frostpine_reserve"
O = "owxfr_"
FIELD = (-1254, 105, -440, "tuff")
ROUTE_INDEX = 162
AXE = "minecraft:wooden_axe[custom_model_data=423210,custom_data~{stillwing:{tool:1b}}]"
TIMBER = {q: f"minecraft:stick[custom_model_data=423211,custom_data={{stillwing:{{timber:1b,quality:{q}}}}}]"
          for q in (1, 2, 3)}
GATES = ("owca_gate", "owpa_gate", "owxt_gate", "owxft_gate", "owxk_gate")


def build(source):
    proof = plan(source)
    if tuple(proof["route"][ROUTE_INDEX]) != FIELD or proof["hostedSha256"] != HOSTED:
        raise ValueError("unreviewed exact Frostpine field turnout")
    functions = {}
    def put(name, *lines):
        functions[name] = "\n".join(lines) + "\n"
    def setv(key, value, actor="@s"):
        return f"scoreboard players set {actor} {O}{key} {value}"
    def call(name):
        return f"function {NS}:{name}"
    def stop(condition):
        return f"execute unless {condition} run return 0"
    def say(text):
        return "tellraw @s " + json.dumps({"text": text})
    def need(condition, text):
        return f"execute unless {condition} run return run " + say(text)
    deps = [stop(f"score #armed {gate} matches 1") for gate in GATES]
    held = f"items entity @s weapon.mainhand {AXE}"
    put("load", f"scoreboard objectives add {O}order trigger",
        *(f"scoreboard objectives add {O}{key} dummy" for key in ("gate","state","stock","amount","paid")),
        setv("gate",0,"#armed"),f"scoreboard players reset * {O}order")
    put("operator/arm", *deps, setv("gate",1,"#armed"), "return 1")
    put("operator/disarm", setv("gate",0,"#armed"), f"scoreboard players reset * {O}order","return 1")
    put("profile", stop(f"score #armed {O}gate matches 1"), *deps, stop("dimension minecraft:overworld"),
        stop("entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owze.issued,nbt={DeathTime:0s},scores={owz_realm=1,owz_entry_safe=0,owxw_r1=4,owze_id=1..,owze_dur=0..12}]"),
        stop("function origins_canonical_class:eligible/starter_slot_1"), "return 1")
    put("court",stop(f"function {NS}:profile"),stop("function origins_canonical_repair_kit:court"),"return 1")
    x,y,z,ground=FIELD
    put("field", stop(f"function {NS}:profile"), stop(f"loaded {x} {y} {z}"),
        stop(f"entity @s[x={x+.5},y={y},z={z+.5},distance=..0.70,nbt={{OnGround:1b}}]"),
        stop(f"block {x} {y-1} {z} minecraft:{ground}"),
        *(stop(f"block {x} {y+i} {z} minecraft:air") for i in range(2)), "return 1")
    put("tick",stop(f"score #armed {O}gate matches 1"),
        *(f"execute as @a[scores={{{O}order={scope}}}] at @s run {call('dispatch')}" for scope in ("1..","..-1")),
        f"execute as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s if function {NS}:profile run scoreboard players enable @s {O}order")
    put("dispatch", f"execute if function {NS}:profile if score @s {O}order matches 1 run {call('menu')}",
        f"execute if function {NS}:profile if score @s {O}order matches 2 run {call('fund')}",
        f"execute if function {NS}:profile if score @s {O}order matches 3 run {call('draw')}",setv("order",0))
    put("menu",say("Frostpine Field Reserve: pay one Q1 Timber at the Stillwing workbench and keep two Timber for a home kit. Your payment buys one field repair: three axe uses, not free Timber."),
        say("From Road Shoulder, take High Shoulder south and look left for the standing spruce at Upper Tree Bank. Draw at the tuff turnout (X -1254 / Z -440) when your axe has three uses or fewer. /trigger owxfr_order set 2 to fund; set 3 at the turnout to draw."),
        say("Three accepted hits cut Timber. Follow the sparks on later hits for better grades; keep Q2 and Q3 for workshop use."))
    counts = []
    for item in TIMBER.values():
        counts.extend((f"execute store result score @s {O}amount run clear @s {item} 0",
                       f"scoreboard players operation @s {O}stock += @s {O}amount"))
    put("fund",need(f"function {NS}:court","Fund this reserve only at the Stillwing workbench."),
        need(held,"Hold your issued Stillwing Hand Axe."),
        f"execute if score @s {O}state matches 1.. run return run "+say("This reserve was already funded or used."),
        setv("stock",0),*counts,
        need(f"score @s {O}stock matches 3..","Keep two genuine Frostpine Timber after paying one Q1; nothing spent."),
        f"execute store result score @s {O}paid run clear @s {TIMBER[1]} 1",
        need(f"score @s {O}paid matches 1","One genuine Q1 is required; no premium timber was spent."),
        setv("state",1),say("One Q1 Timber paid. Your personal field reserve is ready at the turnout."))
    put("draw",need(f"function {NS}:field","Draw at the Upper Tree Bank trail turnout."),
        need(held,"Hold your issued Stillwing Hand Axe."),
        need(f"score @s {O}state matches 1","No funded reserve remains."),
        need("score @s owze_dur matches 0..3","Your axe still has four or more uses; reserve retained."),
        setv("state",2),"scoreboard players add @s owze_dur 3",say("Field reserve spent: three working blows restored."))
    return functions


def write(source, output):
    functions = build(source)
    with ZipFile(output, "x") as z:
        entries = {"pack.mcmeta":json.dumps({"pack":{"pack_format":48,"description":"ORIGINS Frostpine Field Reserve (OFF)"}})}
        entries.update({f"data/minecraft/tags/function/{tag}.json":json.dumps({"values":[f"{NS}:{tag}"]})
                        for tag in ("load","tick")})
        entries.update({f"data/{NS}/function/{name}.mcfunction":body for name,body in functions.items()})
        for name, body in sorted(entries.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),body,ZIP_DEFLATED,compresslevel=9)
    return sha256(output.read_bytes()).hexdigest()


if __name__ == "__main__":
    a = ArgumentParser(description=__doc__)
    a.add_argument("source",type=Path)
    a.add_argument("output",type=Path)
    x = a.parse_args()
    print(write(x.source,x.output))
