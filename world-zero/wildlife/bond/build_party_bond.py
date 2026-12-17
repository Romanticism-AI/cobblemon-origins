"""Build separate OFF private party-Bond inputs; no install/activation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
CAT = "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2"
LOADER = "ea300b841949a290641db8c137e3da205462a089a7472d8f1657179fd23bcf4a"
NS = "origins_pidgey_bond"


def catalogue(path):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=CAT:
        raise ValueError("unreviewed Stage-II catalogue")
    data=json.loads(raw)
    matches=[x for x in data["registry"] if x["id"]=="F004"]
    if len(matches)!=1:
        raise ValueError("missing or duplicate F004")
    row=matches[0]
    if (row["species"],row["class"],row["types"],row["realms"],row["approval"])!=(
            "Pidgey","Hunter",["Normal","Flying"],["Articuno","Zapdos","Moltres"],"user_approved"):
        raise ValueError("not the approved root Hunter path")
    if not any(s.startswith("F004:") and "Quick Attack" in s for s in data["approvedNotes"]):
        raise ValueError("missing approved capability entry")
    return row


def pack(row):
    if row["species"]!="Pidgey": raise ValueError("unsupported species")
    files={"pack.mcmeta":json.dumps({"pack":{"pack_format":48,"description":"Private Pidgey party Bond, OFF"}})}
    def fn(name,*commands):
        files[f"data/{NS}/function/{name}.mcfunction"]="\n".join(commands)+"\n"
    for hook in ("load","tick"):
        files[f"data/minecraft/tags/function/{hook}.json"]=json.dumps({"values":[f"{NS}:{hook}"]})
    off=("scoreboard players set #armed owbo_gate 0","scoreboard players reset * owbo_offer",
         "tag @a remove owbo.ready","tag @a remove owbo.request","tag @a remove owbo.tick","tag @a add owbo.reset")
    fn("load","scoreboard objectives add owbo_gate dummy","scoreboard objectives add owbo_offer trigger",*off)
    fn("operator/disarm",*off,"return 1")
    fn("operator/arm","execute unless score #armed owca_gate matches 1 run return 0",
       "execute unless score #armed owpa_gate matches 1 run return 0",
       "scoreboard players set #armed owbo_gate 1","return 1")
    fn("court","execute unless score #armed owbo_gate matches 1 run return 0",
       "execute unless function origins_canonical_class:eligible/starter_slot_1 run return 0",
       "execute unless function origins_canonical_class:court run return 0",
       "execute unless entity @s[tag=owbo.tester] run return 0",
       "execute unless score @s owzp_class matches 3 run return 0",
       "execute unless score @s owzp_lv matches 2..10 run return 0","return 1")
    fn("tick","execute unless score #armed owbo_gate matches 1 run tag @a add owbo.reset",
       "execute unless score #armed owbo_gate matches 1 run return 0",
       f"execute as @a[tag=owbo.tester,scores={{owzp_class=3,owzp_lv=2..10}}] at @s if function origins_canonical_class:eligible/starter_slot_1 run tag @s add owbo.tick",
       f"execute as @a at @s if function {NS}:court run function {NS}:player",
       "scoreboard players reset @a[scores={owbo_offer=1..}] owbo_offer",
       "scoreboard players reset @a[scores={owbo_offer=..-1}] owbo_offer")
    fn("player",f"execute unless function {NS}:court run return 0",
       f"execute if score @s owbo_offer matches 1 run function {NS}:offer",
       f"execute if score @s owbo_offer matches 2 run function {NS}:status",
       "scoreboard players enable @s owbo_offer")
    fn("offer",f"execute unless function {NS}:court run return 0",
       "execute unless score @s owbo_offer matches 1 run return 0",
       "tag @s add owbo.request",
       'tellraw @s {"text":"Pidgey Bond requested. The private provider checks your own lead party slot; only exact owned Pidgey qualifies.","color":"aqua"}')
    # The status is diagnostic, never an action or a future authenticated proof.
    fn("status",f"execute unless function {NS}:court run return 0",
       'execute if entity @s[tag=owbo.ready] run tellraw @s {"text":"Pidgey party Bond is active for this private session. Quick Attack is not installed by this bridge.","color":"green"}',
       'execute unless entity @s[tag=owbo.ready] run tellraw @s {"text":"No verified Pidgey party Bond. Check the lead party slot and the native provider.","color":"gray"}')
    files["origins-party-bond-verified-scope.json"]=json.dumps({"catalogue_sha256":CAT,"family":"F004",
        "role":"Hunter","root_species":"cobblemon:pidgey","provider":"current native authenticated lead",
        "default_off":True,"combat_effects":False,"live_tested":False},sort_keys=True)
    return files


def write_zip(path, files):
    with ZipFile(path,"x") as z:
        for name,value in sorted(files.items()):
            z.writestr(ZipInfo(name,date_time=(2026,1,1,0,0,0)),value,compress_type=ZIP_DEFLATED)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("catalog","loader","javac","jar","pack"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    row=catalogue(a.catalog)
    if sha256(a.loader.read_bytes()).hexdigest()!=LOADER: raise ValueError("unreviewed Fabric Loader")
    if a.jar.resolve()==a.pack.resolve() or a.jar.exists() or a.pack.exists():
        raise ValueError("expected two separate fresh output paths")
    with TemporaryDirectory() as d:
        root=Path(d)
        subprocess.run([str(a.javac),"-Werror","-Xlint:all","--release","21","-cp",str(a.loader),"-d",d,
                        str(HERE/"PidgeyPartyBond.java")],check=True)
        files={str(f.relative_to(root)):f.read_bytes() for f in root.rglob("*.class")}
        files["fabric.mod.json"]=(HERE/"fabric.mod.json").read_bytes()
        write_zip(a.jar,files)
    write_zip(a.pack,pack(row))


if __name__=="__main__":
    main()
