"""Exact review-only corrected signature coverage. No proposed cost is promoted."""
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
INDEX_SHA="7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176"
PILOT={"origins_signature:f028/trackplate_greaves":{"grade":1,"routes":["common_only","rare_substitution"],"requiresLevel":3},"origins_signature:f075/pursuit_horn":{"grade":3,"routes":["common_only","rare_substitution"],"requiresLevel":7}}
def build(raw):
 assert hashlib.sha256(raw).hexdigest()==INDEX_SHA
 d=json.loads(raw);assert d["nativeIssuance"] is False and len(d["rows"])==106
 families={f"F{i:03}":[]for i in range(1,91)}
 for r in d["rows"]:
  item=r["identity"];pilot=PILOT.get(item)
  if pilot:assert r["detachedEligible"];status="corrected_paid_pilot_candidate"
  elif r["detachedEligible"]:status="detached_visual_eligible_no_exact_paid_native_rule"
  elif r["role"]=="Guardian":status="guardian_signature_reserved_no_paid_title"
  elif r["slot"] is None:status="unresolved_name_slot_no_selector"
  else:status="held_name_or_art_no_issuance"
  families[r["family"]].append(dict(identity=item,label=r["label"],species=r["species"],role=r["role"],slot=r["slot"],status=status,pilot=pilot,active=False))
 assert all(families.values())
 return dict(schema="origins/corrected-signature-coverage/1",source=INDEX_SHA,families=90,pieces=106,detachedReviewEligible=sum(r["detachedEligible"]for r in d["rows"]),exactPaidPilotPieces=len(PILOT),exactPaidPilotRoutes=4,activeNativeIssuance=0,roots=families)
if __name__=="__main__":
 data=build((ROOT/"stage33_signature_native_carriers.json").read_bytes())
 print(json.dumps(data,indent=2,sort_keys=True)+"\n")
