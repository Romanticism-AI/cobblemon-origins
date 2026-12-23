"""Derive V2 candidate sensitivity from verified actual 12 native stock GameTest samples.
No runtime activation, no source remount, not a rate or per-ability approval.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
LS=(1,3,6,10)
ROOTS={"Articuno":("cobblemon:swinub",(6,7,9,11)),"Zapdos":("cobblemon:spearow",(6,7,8,11)),"Moltres":("cobblemon:numel",(6,7,9,12))}
V1=HERE/"corrected_combat_base_curve.tsv"
V2=HERE/"corrected_combat_base_curve_v2.tsv"
def h(raw):return sha256(raw).hexdigest()
def read_curve(path):
    lines=path.read_text().splitlines()
    assert lines[0]=="level\tbaseB_milli_fieldHP\tbaseH_milli_fieldHP"
    return {int(x): (int(b),int(a)) for x,b,a in (line.split("\t") for line in lines[1:])}
def hits(hp_milli, nominal_milli):
    assert hp_milli>0 and nominal_milli>0
    return (hp_milli + nominal_milli - 1)//nominal_milli
def analyze(receipt:Path):
    raw=receipt.read_bytes();j=json.loads(raw)
    assert j["actualGameTestServerExecuted"] is True and j["nativeAuthenticationObserved"] is False and j["productionRuntimeMounted"] is False and j["stockBalanceRatified"] is False
    assert j["reportSha256"]=="4a529f9076ed04cdd1fa35502fc1cb4e6c2f40e20e7af664ff39f5563e40a7f2"
    assert j["logSha256"]=="3bc3556ec6dcfcd916f529408ed541f491c5eed3654e4181c193978ee5fa2629"
    assert j["sourceFiles"]["qa/native/gametest/OriginsStockBalanceGameTest.java"]=="081f04d7641ce35a77d27d266397bdda4f37f9bf0dc9d172a01bbee050a520ab"
    v1,v2=read_curve(V1),read_curve(V2);assert set(v1)==set(v2)==set(range(1,11))
    assert all(v2[l]==(1000+125*(l-1),v1[l][1]) for l in v2)
    rows=[];seen=set()
    # The existing verified ordinary gear caps are Power=1200bps and Spirit=1200bps
    # additive for matching elemental direct damage. V2 does not change these caps.
    # Skill multipliers sample the existing 85% Gaze / 100% reference / 135% Maul / 160% Grit shape.
    multipliers=(85,100,135,160);gear=(0,1200,2400)
    for s in sorted(j["stockBalanceSamples"],key=lambda v:(v["realm"],v["level"])):
        realm,level=s["realm"],s["level"];species,hp=ROOTS[realm]
        assert level in LS and (realm,level) not in seen;seen.add((realm,level))
        assert s["species"]==species and s["fieldMaxHp"]==hp[LS.index(level)] and s["hpIv"]==15 and s["hpEv"]==0 and s["mockStockAttackOnly"] is True
        assert s["fieldHpBefore"]==s["fieldMaxHp"] and s["fieldLossHp"]==v1[level][0]/1000 and s["nominalBMilliHp"]==v1[level][0]
        assert s["fieldHpAfter"]==s["fieldHpBefore"]-s["fieldLossHp"] and s["absorptionBefore"]==s["absorptionAfter"]==0
        assert s["pokemonHpAfter"]==s["pokemonHpBefore"]==s["pokemonMaxHp"]
        field=int(s["fieldMaxHp"]*1000);base=v2[level][0]
        scaled=[]
        for pct in multipliers:
            neutral=base*pct//100
            for bps in gear:
                projected=neutral*(10_000+bps)//10_000
                scaled.append({"abilityPercentB":pct,"gearAddedBps":bps,"mode":"model-only","damageMilliFieldHp":projected,"nominalResolvedHits":hits(field,projected)})
        rows.append({"measured":s,"v1NominalHits":hits(field,v1[level][0]),"v2BaseMilliFieldHp":base,"v2HealingMilliPlayerHpUnchanged":v2[level][1],"v2NominalBaseHits":hits(field,base),"sensitivity":scaled})
    assert seen=={(r,l) for r in ROOTS for l in LS}
    old=[r["v1NominalHits"] for r in rows];new=[r["v2NominalBaseHits"] for r in rows]
    assert min(old)==2 and max(old)==3 and min(new)==5 and max(new)==6
    values=[m["nominalResolvedHits"] for r in rows for m in r["sensitivity"]]
    return {"schema":"origins/corrected-field-balance-v2-review/1","actualStockMeasurementSource":{"receiptSha256":h(raw),"reportSha256":j["reportSha256"],"logSha256":j["logSha256"],"actualStockSamples":len(rows)},"oldCurvePin":h(V1.read_bytes()),"candidateCurvePin":h(V2.read_bytes()),"v1NominalBaseHitRange":[min(old),max(old)],"v2NominalBaseHitRange":[min(new),max(new)],"sensitivityAllResolvedHitRange":[min(values),max(values)],"sensitivityNotes":"Model only; stock max field HP measured, not actual timed hunt. Gear maximum added BPS 1200 Power or 2400 Power+matching Spirit; no armor/immunity/crit/proc, movement or cooldown timings. Healing H remains V1 player HP curve, not sampled by monster field damage.","rows":rows,"selectedByDefault":False,"fieldCombatMounted":False,"balanceRatified":False}
if __name__=="__main__":
    p=ArgumentParser();p.add_argument("receipt",type=Path);p.add_argument("--out",type=Path);a=p.parse_args();result=analyze(a.receipt)
    if a.out:a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(f"Exact stock samples {len(result['rows'])}; V1 hits {result['v1NominalBaseHitRange']}; V2 hits {result['v2NominalBaseHitRange']}; sensitivity {result['sensitivityAllResolvedHitRange']}; candidate OFF")
