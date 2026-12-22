"""Exact corrected DROP candidate descriptor book from immutable Stage II source.
Preserves canonical 77 + supplementary 13 rates and all153 actual carrier stack templates."""
import json,hmac,hashlib,sys
from pathlib import Path
from uuid import UUID
from corrected_owner_fence import canonical,need,WOODLAND,GEOMETRY,PACKSET,sh
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"wildlife"/"renewable_population"),str(ROOT/"wildlife")]
from reward_outbox import source_book
from canonical_drop_tables import Victory,_plan
CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2"
POLICY="1a12f4df7184addc9c548afe416db82bfe2f0c15fce3fee26dc2ac8dc3e515bf"
SCHEMA="origins/corrected-woodland-drop-book/1"
ROLL="origins/corrected-woodland-selected-ordinary-roll/1"
def h(raw):return hashlib.sha256(raw).hexdigest()
class DropBook:
 def __init__(self,catalog):
  need(type(catalog)is bytes and h(catalog)==CATALOG,"exact StageII canonical drop source required")
  policy,profiles,rows=source_book(catalog);need(policy==POLICY and len(rows)==90,"exact canonical 90 drop policy")
  items={};families={}
  for row in rows:
   out=[]
   for r in row["drops"]:
    item=r["itemIdentity"];stack=r["nativeStack"]
    need(item.startswith("origins:drop_") and (item not in items or items[item]==stack) and r["units"]==1,"exact stable 153 drop item")
    items[item]=stack;out.append(dict(item=item,category=r["category"],chance=r["chance_percent"],units=r["units"]))
   families[row["family"]]=dict(species=row["species"],realms=sorted(x.lower() for x in row["realms"]),drops=sorted(out,key=lambda x:x["item"]))
  need(len(items)==153 and len(families)==90,"incomplete corrected carrier source roster")
  self.rows=rows;self.profiles=profiles;self.families=families;self.items=items;self.policy=policy
  self.raw=canonical(dict(schema=SCHEMA,catalog=CATALOG,policy=POLICY,stage=WOODLAND,geometry=GEOMETRY[WOODLAND],packset=PACKSET,nativeApproval=False,families=families,items=items));self.sha=h(self.raw)
 def roll(self,source,root_key,scope):
  need(type(root_key)is bytes and len(root_key)==32 and any(root_key) and source["reason"]=="NATIVE_PVW_DEFEAT" and source["faced"] is True and source["sourceRawSha"]==source["terminalSha"],"exact ordinary terminal roll required")
  f=self.families.get(source["family"]);profile=self.profiles.get(source["family"])
  need(f is not None and profile is not None and f["species"]==source["species"] and source["realm"]in f["realms"],"terminal species/realm outside exact drop book")
  # Independent per-category canonical rejection-sampled roll; mutable owner or realm do not reroll battle/specimen.
  scoped=hmac.digest(root_key,canonical([ROLL,scope,self.policy,self.sha]),"sha256")
  v=Victory(UUID(hex=source["battle"]),UUID(hex=source["pokemon"]),UUID(hex=source["actor"]),source["species"],source["realm"].title(),source["family"],"native_victory",True,1,True)
  _,drops=_plan(v,profile,scoped);r=next(row for row in self.rows if row["family"]==source["family"]);ids={(x["name"],x["category"]):x["itemIdentity"]for x in r["drops"]}
  return tuple(sorted(ids[x.name,x.category]for x in drops))
if __name__=="__main__":
 from argparse import ArgumentParser
 p=ArgumentParser();p.add_argument("catalog",type=Path);p.add_argument("out",type=Path);a=p.parse_args();book=DropBook(a.catalog.read_bytes());a.out.write_bytes(book.raw);print(book.sha)
