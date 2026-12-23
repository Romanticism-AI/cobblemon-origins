"""Read exact 43-provider Woodland OFF bytes; source review only, no score writes."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ACTIVE={"#armed/owca_gate","#armed/owpa_gate","#articuno/owxw_gate","#zapdos/owxw_gate","#moltres/owxw_gate","#onboard/owxw_xp_gate"}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("datapacks",type=Path);p.add_argument("output",type=Path);args=p.parse_args()
 roster=(ROOT/"wildlife/native/renewable_population/Full43NativeRoster.java").read_text();wood=(ROOT/"wildlife/native/renewable_population/Woodland43NativeRoster.java").read_text()
 pins=dict(re.findall(r'Map\.entry\("([^"]+\.zip)","([0-9a-f]{64})"\)',roster));core=re.search(r'Map\.entry\("core","([0-9a-f]{64})"\)',wood).group(1);pins["ORIGINS-World-Zero-1.21.1.zip"]=core
 actual={p.name for p in args.datapacks.glob("*.zip")};assert actual==set(pins),(actual-set(pins),set(pins)-actual)
 functions={};ticks={};loads={}
 for name,h in sorted(pins.items()):
  raw=(args.datapacks/name).read_bytes();assert sha(raw)==h,(name,h,sha(raw))
  with zipfile.ZipFile(args.datapacks/name) as z:
   for n in z.namelist():
    m=re.fullmatch(r"data/([^/]+)/function/(.+)\.mcfunction",n)
    if not m:continue
    ident=m[1]+":"+m[2];assert ident not in functions;body=z.read(n).decode();functions[ident]=body
    if m[2].endswith("load") or m[2]=="load":loads[ident]=[x for x in body.splitlines() if re.match(r"scoreboard players set #[^ ]+ [^ ]+ 0$",x)]
    if m[2].endswith("tick") or m[2]=="tick":ticks[ident]=[x for x in body.splitlines() if "owca_gate" in x or "owpa_gate" in x or "owxw_gate" in x or "owxw_xp_gate" in x]
 zero={a[3]+"/"+a[4] for lines in loads.values() for x in lines if len(a:=x.split())==6}
 assert ACTIVE<=zero
 # Exact stock top-level and nested commands protected by runtime source,
 # including direct onboarding invocations and historical paid finish.
 targets=["origins_canonical_class:input",*[f"origins_canonical_class:adopt/{i}" for i in range(1,6)]]
 for realm in ("articuno","zapdos","moltres"):
  targets += [f"origins_canonical_arrival:{p}/{realm}" for p in ("choose","respawn")]
  targets += [f"origins_canonical_contract:{p}/{realm}" for p in ("start","mouth","field","finish","cancel")]
  targets += [f"origins_canonical_contract:onboarding/{realm}/{i}" for i in range(1,4)]
 assert set(targets)<=functions.keys()
 gate=(ROOT/"wildlife/native/renewable_population/CorrectedOriginGateAuthority.java").read_text()
 off_section=gate.split("private static final List<Gate> OFF=")[1].split("private static final Map")[0]
 off={a+"/"+b for a,b in re.findall(r'new Gate\("([^"]+)","([^"]+)"\)',off_section)}
 assert not ACTIVE&off and "#talents/owtal_gate" in off and "#build/owz_state" in off and (off-{"#build/owz_state"})<=zero
 proof=json.loads((ROOT/"qa/gameplay/fixtures/Stillwing-Canonical-Arrival-Proof.json").read_text())
 assert len(proof["archive"]["pad"])==9 and all(len(v["pad"])==9 for v in proof["realms"].values())
 v={"schema":"origins/corrected-origin-gate-source-review/1","status":"SOURCE_REVIEW_ONLY_NO_SCORE_MUTATION_NO_AUTHENTICATED_ACTOR","packPins":pins,"packCount":len(pins),"functionCount":len(functions),"activeOnly":sorted(ACTIVE),"legacyStillOff":sorted(off),"nativeProtectedStockFunctions":{k:sha(functions[k].encode()) for k in sorted(targets)},"tickConsumers":{k:v for k,v in ticks.items() if v},"geometryPads":{"count":36,"airChecks":108,"source":sha((ROOT/"qa/gameplay/fixtures/Stillwing-Canonical-Arrival-Proof.json").read_bytes())},"limits":["other native unit gates remain independently reviewed; no broad stock activation","actual loaded pads, spawnRadius, zero clients and Ed25519 lease must be verified by native gate authority","source-only: no score writes, no runtime launch, no real client"]}
 args.output.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n");print(f"{len(pins)} exact packs, {len(functions)} functions, {len(targets)} protected stock functions, {len(off)} legacy off; {sha(args.output.read_bytes())}")
if __name__=="__main__":main()
