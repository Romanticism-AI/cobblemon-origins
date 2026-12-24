"""Exact current selectable roster and explicit remaining effect authorities.
No synthetic route counts, native registration, production balance or promotion.
"""
from collections import Counter
from hashlib import sha256
import json,re
from pathlib import Path
from generate_corrected_exact_roots import exact_manifest

HERE=Path(__file__).resolve().parent
# Each review is tied to a real design/native source, never a generic role spell.
HELD={
'F001':('NativeCorrectedSturdy.java','Exact selected native F001 final post-absorption one-heart replacement, required production seam and actual stock mock readback proven; independently saved 1800t/once-per-encounter V2 candidate and bounded worker.','No separately approved authenticated F001 physical encounter source; numerical V2 remains candidate. Passive not a selectable command.'),
'F002':('IgglybuffSing.java','Server radial visible hostile cohort + native sleep instance authorization/expiry, independent from ordinary Cobblemon pose.','Radius/duration/cooldown not ratified; actual sleep source required.'),
'F003':('MagikarpDesperateFighter.java','Actual scoped direct Warrior attack with native low-health crossing and one positive readback.','Threshold/cooldown/extra damage unratified.'),
'F005':('PsyduckHeadacheProposal.java','Separate exact incoming confusion/mitigation direction; new Reedlock field geometry is not a grant.','Design proposal only; effect and coefficients await review.'),
'F008':('BergmiteGlacialRecovery.java','Actual positive hostile loss, independently witnessed glacial climate and exact owner capped recovery.','Heal amount/window/cooldown not ratified.'),
'F009':('NativeBuizelWadingGround.java','Actual native still-source/dry shore swept terrain observation passed in isolated stock mock; F009 pure corridor existing. Need actual first visible hostile, signed site plus exact server reposition/readback and durable cooldown.','Private numeric knobs unratified; no owned scope or native movement writer.'),
'F010':('ChinglingHelpingHand.java','Actual consenting party roster and recipient one-use original offensive hit/effect.','Duration/radius/multiplier unratified; independent party consent and outgoing write source missing.'),
'F011':('CleffaCuteCharm.java','Exact radial visible hostile cohort, own direct incoming hostile source, one strongest-only mitigation lane.','Numeric mitigation/radius/lifetime/CD unratified.'),
'F012':('FrillishHex.java','Verified own Abyssal Sting poison instance and exact positive independent Hex hit.','Actual poison predecessor and coefficient unavailable.'),
'F025':('CorrectedSphealBreakwaterNativeBank.java','Exact Breakwater Brace 30% first frontal direct hit; native stock mock proves postarmor/absorption and one-use; typed offthread worker/cooldown and exact retaliation read-only native witness. Pack Shelter separately needs consenting party/Roll endpoint.','No exact approved F025 authored/owned actor scope or mounted selectable route.'),
'F026':('SquirtleShellBrace.java','Actual 35% first frontal direct and exact 55-degree cutoff in stock mock; actual fully absorbed hit proves native operand and detached exact Torrent >=5% max HP threshold, not real native Torrent charge. Need actual selected Shell Brace/Water Jet and durable custody.','No actual authenticated F026 site, native live cast, consumed charge or positive Water Jet hit.'),
'F081':('RhyhornRockHead.java','Actual first positive Take Down swept grounded charge and incoming frontal mitigation, exclusive and visible.','No native reviewed Take Down predecessor.'),
'F083':('SandshrewSandVeil.java','Actual independently settled Sand Curl/block predecessor and native exact eligible direct hit.','No verified native prerequisite or independent writer.'),
'F089':('OnixFaultline.java','Actual swept grounded first line crossing, exact damage/slow/threat receipt and Rock Head incoming guard.','No independently authenticated crossing source/threat settlement.'),
}
def audit():
    data=exact_manifest()
    roster={}
    for line in data.decode('ascii').splitlines():
        family,species,role=line.split('\t');roster[family]={'species':species,'role':role,'selectable':[]}
    scheduler=(HERE/'PrivateCombatInputScheduler.java').read_text()
    enum=scheduler.split('final String family')[0]
    factories=(HERE/'CorrectedNativeBondFactories.java').read_text()
    skills=re.findall(r'([A-Z][A-Z0-9_]*)\("F(\d+)",Role\.([A-Z_]+),\d+\)',enum)
    assert len({s[0] for s in skills})==len(skills)
    for name,n,role in skills:
        if role=='GUARDIAN_RESERVED':continue
        family=f'F{int(n):03d}';assert roster[family]['role'].upper()==role
        assert re.search(r'\bcase\s+'+re.escape(name)+r'\s*->',factories),name
        roster[family]['selectable'].append(name)
    held={k for k,v in roster.items() if not v['selectable']}
    assert held==set(HELD),f'held cohort changed, review exact new sources: {held ^ set(HELD)}'
    reviews={}
    for family,(source,needed,blocker) in HELD.items():
        path=HERE/source;assert path.is_file()
        reviews[family]={**roster[family],'existingSource':source,'sourceSha':sha256(path.read_bytes()).hexdigest(),'neededAuthority':needed,'blocker':blocker}
    return {'schema':'ORIGINS-CORRECTED-ROOT-HELD-EFFECTS-AUDIT-V1','canonicalRootSha':sha256(data).hexdigest(),'schedulerSha':sha256(scheduler.encode()).hexdigest(),'factorySha':sha256(factories.encode()).hexdigest(),'typedEnum':len(skills),'selectableCandidates':sum(len(x['selectable']) for x in roster.values()),'rootsWithSelectables':90-len(held),'heldByRole':dict(sorted(Counter(x['role'] for x in reviews.values()).items())),'held':reviews,'nextReviewedNativeCandidate':['F025','F026','F009'],'runtimeMounted':False,'authenticatedClientTest':False}
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path);a=p.parse_args()
    raw=json.dumps(audit(),indent=2,sort_keys=True)+'\n'
    if a.out:a.out.write_text(raw)
    else:print(raw,end='')
