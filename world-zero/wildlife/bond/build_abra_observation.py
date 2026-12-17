"""Private F007 native lead-observation request (OFF); no affinity, ring or Blink."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from build_party_bond import CAT,write_zip

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from canonical_rift_ring import approved  # noqa: E402

NS="origins_abra_lead_observation"


def build(catalog):
    if sha256(catalog.read_bytes()).hexdigest()!=CAT:
        raise ValueError("unreviewed Stage-II catalogue")
    approved(catalog)
    files={"pack.mcmeta":json.dumps({"pack":{"pack_format":48,"description":"Private native Abra lead observation OFF"}})}
    def fn(name,*cmds):
        files[f"data/{NS}/function/{name}.mcfunction"]="\n".join(cmds)+"\n"
    def call(name):
        return f"function {NS}:{name}"
    def guard(q):
        return f"execute unless {q} run return 0"
    for hook in ("load","tick"):
        files[f"data/minecraft/tags/function/{hook}.json"]=json.dumps({"values":[f"{NS}:{hook}"]})
    gates=[guard("score #armed owca_gate matches 1"),guard("score #armed owpa_gate matches 1")]
    off=["scoreboard players set #armed owba_gate 0","scoreboard players reset * owba_check","tag @a remove owba.request"]
    fn("load","scoreboard objectives add owba_gate dummy","scoreboard objectives add owba_check trigger",*off)
    fn("operator/arm",*gates,"scoreboard players set #armed owba_gate 1","return 1")
    fn("operator/disarm",*off,"return 1")
    fn("scope",guard("score #armed owba_gate matches 1"),*gates,
       guard("function origins_canonical_class:eligible/starter_slot_1"),
       guard("function origins_canonical_class:court"),
       guard("entity @s[tag=owba.tester,scores={owz_realm=1,owpa_home=1,owzp_class=4,owzp_lv=2..10}]"),"return 1")
    fn("tick",*gates,guard("score #armed owba_gate matches 1"),
       f"execute as @a[tag=owba.tester] at @s if {call('scope')} run {call('player')}",
       "scoreboard players reset @a[scores={owba_check=1..}] owba_check",
       "scoreboard players reset @a[scores={owba_check=..-1}] owba_check")
    fn("player","execute if score @s owba_check matches 1 run tag @s add owba.request",
       "scoreboard players enable @s owba_check")
    files["origins-abra-native-observation.json"]=json.dumps(dict(family="F007",catalog_sha256=CAT,
        root="cobblemon:abra",affinity_granted=False,native_ring_tag_issued=False,blink_enabled=False,
        native_player_tested=False,default_off=True),sort_keys=True)
    return files


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--catalog",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    write_zip(a.out,build(a.catalog))
