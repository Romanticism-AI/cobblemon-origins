"""Compact reproducible index of exact bundled-engine studies; no native play or approval."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json,statistics
from pathlib import Path
from check_stage33_guardian_witnesses import STAGE
from verify_reedglass_optional_pair import CATALOG,JAR,need
from simulate_guardian_multi import SHOWDOWN
REPORTS={
 'fulgarBlockingScreen':'ORIGINS-Fulgar-Stage33-Stock-Counterplay-Screen.json',
 'fulgarBlockingHoldout':'ORIGINS-Fulgar-Stage33-Stock-Counterplay-Holdout.json',
 'fulgarBlockingFinalHoldout':'ORIGINS-Fulgar-Stage33-Stock-Counterplay-Final-Holdout.json',
 'fulgarOrdinaryCandidate':'ORIGINS-Fulgar-Stage33-Ordinary-Pair-Candidate.json',
 'fulgarTunedBlocked97':'ORIGINS-Fulgar-Stage33-Tuned-F003-97.json',
 'fulgarTunedOrdinary97':'ORIGINS-Fulgar-Stage33-Tuned-Ordinary-97.json',
 'fulgarTunedBlocked129':'ORIGINS-Fulgar-Stage33-Tuned-F003-129.json',
 'fulgarTunedOrdinary129':'ORIGINS-Fulgar-Stage33-Tuned-Ordinary-129.json',
 'reedglassInitial':'ORIGINS-Reedglass-Stage33-Poliwag-Stock-Screen.json',
 'reedglassHoldout':'ORIGINS-Reedglass-Stage33-Poliwag-Stock-Holdout.json',
 'reedglassFinal':'ORIGINS-Reedglass-Stage33-Poliwag-Final-Independent-Holdout.json',
 'eightPairAdmission':'ORIGINS-Stage33-Eight-Pair-Admission-Level-Balance.json',
 'eightPairHoldout':'ORIGINS-Stage33-Eight-Pair-Admission-Level-Holdout.json',
 'fiveSoloAdmission':'ORIGINS-Stage33-Five-Solo-Admission-Balance.json',
 'fulgarBlockedEnvironmental':'ORIGINS-Fulgar-F003-Environmental-Stock-Action.json',
 'eightIdentity':'ORIGINS-Stage33-Guardian-Elemental-Identity-Candidates.json',
 'eightIdentityExpanded':'ORIGINS-Stage33-Guardian-Elemental-Expanded-Natural.json',
 'fixedDamageOpen':'ORIGINS-Stage33-Guardian-Elemental-FixedDamage-Open-225.json',
 'fixedDamageProvisional':'ORIGINS-Stage33-Guardian-Elemental-FixedDamage-Draft-225.json',
}
def digest(b):return sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()+b'\n'
def summarize_pair(rows,seeds):
    by=defaultdict(list)
    for r in rows:by[(r['site'],r['variant'])].append(r)
    out=[]
    for (site,variant),group in sorted(by.items()):
        vals=[r['bothDirectDamageAndWin'] for r in group]
        need(all(sum(r[k] for k in ('human','wild','tie','censored'))==seeds and 0<=r['bothDirectDamageAndWin']<=r['human'] for r in group),'invalid pair outcomes')
        out.append(dict(site=site,variant=variant,trials=len(group)*seeds,qualified=sum(vals),humanWins=sum(r['human'] for r in group),
            minPerPairAndOrder=min(vals),maxPerPairAndOrder=max(vals),medianOfPairMedianTurns=statistics.median(r['medianTurns'] for r in group),
            zeroCells=[r['label'] for r in group if r['bothDirectDamageAndWin']==0],guardian=group[0]['guardian'],support=group[0]['support']))
    return out
def summarize_solo(site,doc):
    seeds=doc['seeds'];out=[]
    for v in doc['variants']:
        by=defaultdict(list)
        for r in v['results']:
            p=r['player'];scenario=bool(p.get('scenarioAffordance') or p.get('scenarioCharges'))
            by[(p['level'],scenario)].append(r)
        for (lv,scenario),group in sorted(by.items()):
            need(all(sum(r[k] for k in ('human','wild','tie','censored'))==seeds for r in group),'invalid solo outcomes')
            out.append(dict(site=site,variant=v['guardian']['variant'],level=lv,temporaryScenario= scenario,trials=len(group)*seeds,
                humanWins=sum(r['human'] for r in group),minPerRoot=min(r['human'] for r in group),maxPerRoot=max(r['human'] for r in group),
                medianOfRootMedianTurns=statistics.median(r['medianTurns'] for r in group),guardian=v['guardian'],
                zeroRoots=[r['player']['species']+(':'+r['player']['scenarioVariant'] if 'scenarioVariant' in r['player'] else '') for r in group if r['human']==0],
                scenarioRows=[dict(species=r['player']['species'],scenarioVariant=r['player'].get('scenarioVariant',r['player'].get('scenarioAffordance')),wins=r['human'],medianTurns=r['medianTurns']) for r in group] if scenario else []))
    return out
def build(base):
    reports={}
    for key,name in REPORTS.items():
        raw=(base/name).read_bytes();v=json.loads(raw)
        need(v['stageArchiveSha256']==STAGE and v['catalogSha256']==CATALOG and v['cobblemonSha256']==JAR and v['bundledShowdownSha256']==SHOWDOWN and
            v['authorization'] is v['actualNativeServer'] is v['actualNativeClient'] is False,'wrong unapproved exact native simulation source')
        if 'results' in v:summary=summarize_pair(v['results'],v['seeds']);seeds=v['seeds'];start=v.get('seedStart',1)
        elif 'sites' in v:
            summary=[x for site in v['sites'] for x in summarize_solo(site['site'],site)];seeds=v['sites'][0]['seeds'];start=v['sites'][0].get('seedStart',1)
        else:summary=summarize_solo('reedglass' if key.startswith('reedglass') else 'fulgar',v);seeds=v['seeds'];start=v.get('seedStart',1)
        reports[key]=dict(rawReportSha256=digest(raw),seedsPerCell=seeds,firstSeed=start,lastSeed=start+seeds-1,summary=summary)
    audit_raw=(base/'ORIGINS-All90-Native-Root-Scenario-Access-Final.json').read_bytes();audit=json.loads(audit_raw)
    need(audit['catalogSha256']==CATALOG and audit['cobblemonSha256']==JAR and audit['showdownSha256']==SHOWDOWN and audit['rootCount']==90,'wrong exact native root audit')
    facts=[]
    for name,amount in (('dragonrage',40),('sonicboom',20)):
        m=audit['moveMetadata'][name];need(m['damage']==amount and m['isNonstandard']=='Past','changed exact fixed engine move')
        roots=[dict(root=r['root'],species=r['species'],levels=[o['level'] for o in r['nativeNaturalAtMost10'] if o['move']==name]) for r in audit['rows'] if any(o['move']==name for o in r['nativeNaturalAtMost10'])]
        facts.append(dict(move=name,fixedDamage=amount,roots=roots))
    need({r['root'] for r in facts[0]['roots']}=={'F063','F068','F072'} and {r['root'] for r in facts[1]['roots']}=={'F009'},'wrong exact natural fixed root list')
    return dict(schema='origins/stage33-stock-guardian-balance-evidence-index/1',stageArchiveSha256=STAGE,catalogSha256=CATALOG,cobblemonSha256=JAR,
                showdownSha256=SHOWDOWN,actualNativeServer=False,actualNativeClient=False,actualClassEffect=False,approved=False,activation=False,
                simulationPolicy='Stock native engine, synthetic IV15/EV0 Serious specimens; selected legal moves, no actual player profiles, actual game difficulty not proven.',
                nativeFixedDamageFacts=facts,all90AuditSha256=digest(audit_raw),reports=reports)
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--reports',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    raw=canonical(build(a.reports));a.out.write_bytes(raw);print(digest(raw),len(raw))
