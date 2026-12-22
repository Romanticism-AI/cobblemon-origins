"""Read-only exact corrected basic craft profession contribution. Prior Stage33 paid XP
formula is reused (3 * fixed recipe tier; double only first settled craft per item).
No prior Stage33 receipt, native XP write, title migration or practice flag is granted.
"""
from dataclasses import dataclass
from bisect import bisect_right
from hashlib import sha256
import json
from corrected_gear_journal import CorrectedGearJournal,RECIPES
from corrected_owner_fence import uid,need,canonical
CURVE=(0,16,40,80,132,196,272,360,460,576)
PROFESSIONS=("Artisan","Blacksmith","Alchemist")
DOMAIN=b"origins/corrected-basic-craft-xp-contribution/1\0"
def h(x):return sha256(x).hexdigest()
@dataclass(frozen=True)
class Contribution:
    xp:tuple
    levels_from_basic_only:tuple
    released_paid:int
    evidence_sha:str

class CorrectedBasicGearContribution:
    def __init__(self,journal,recipe_bytes):
        need(type(journal)is CorrectedGearJournal and type(recipe_bytes)is bytes and h(recipe_bytes)==RECIPES,"exact corrected native gear journal and canonical recipe index")
        rows=json.loads(recipe_bytes)["rows"];need(len(rows)==126 and {r["identity"] for r in rows}==set(journal.index),"canonical gear recipe coverage mismatch")
        self.journal=journal;self.recipes={r["identity"]:r for r in rows}
    def calculate(self,owner):
        j=self.journal;o=j.common;need(uid(owner),"invalid corrected basic profession owner")
        def outer():return o.db.execute("SELECT nonce,revision FROM owner_operation WHERE owner=? AND lane='GEAR_CRAFT' AND state='settled' ORDER BY revision",(owner,)).fetchall()
        def local():return j.db.execute("SELECT nonce,revision FROM corrected_gear_operation_v1 WHERE owner=? AND lane='GEAR_CRAFT' AND phase='committed' ORDER BY revision",(owner,)).fetchall()
        initial=outer();all_local=local();seen=[];first=set();total=[0,0,0];released=[]
        for nonce,rev in all_local:
            r=j.local_receipt(nonce);need(r is not None and r.plan.owner_plan.owner==owner and r.plan.owner_plan.revision==rev and r.plan.owner_plan.lane=="GEAR_CRAFT","unknown corrected paid source")
            s=j.settled_receipt(nonce)
            if s is None:
                pending=o.outstanding(owner);need(pending is not None and pending[0]==r.plan.owner_plan and pending[1]in ("started","quarantined"),"missing exact pending common craft")
                continue
            d=s.plan.body["craft"];title=j.settled_title(s.plan.serial);recipe=self.recipes.get(d["item"])
            need(title is not None and title[-1]==nonce and recipe is not None and title[8]==recipe["tier"] and recipe["profession"]==d["profession"] and recipe["realm"]==d["realm"] and recipe["identity"]==title[1],"wrong exact corrected source title/recipe/profession")
            i=PROFESSIONS.index(recipe["profession"]);bonus=recipe["identity"]not in first;first.add(recipe["identity"]);amount=3*recipe["tier"]*(2 if bonus else 1);total[i]=min(CURVE[-1],total[i]+amount)
            seen.append((nonce,rev));released.append((nonce,s.receipt_sha,amount,recipe["profession"]))
        need(initial==seen and outer()==initial and local()==all_local,"unknown/missing/changed corrected settled gear craft source")
        evidence=h(DOMAIN+canonical(dict(stage=o.stage,geometry=o.geometry,packset=o.packset,owner=owner,world=o.world,deployment=o.deployment,released=released)))
        return Contribution(tuple(total),tuple(bisect_right(CURVE,x) for x in total),len(seen),evidence)
