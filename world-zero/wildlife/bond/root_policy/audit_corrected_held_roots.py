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
'F001':('GeodudeSturdy.java','Lethal replacement; final post-absorption predicted HP + actual save/readback + no native death-protection conflict; retain 2 HP.','Cooldown review and native final-loss writer required.'),
'F002':('IgglybuffSing.java','Server radial visible hostile cohort + native sleep instance authorization/expiry, independent from ordinary Cobblemon pose.','Radius/duration/cooldown not ratified; actual sleep source required.'),
'F003':('MagikarpDesperateFighter.java','Actual scoped direct Warrior attack with native low-health crossing and one positive readback.','Threshold/cooldown/extra damage unratified.'),
'F004':('NativePidgeyKeenEye.java','Exact accepted direct hit, current owned Hunter, native visible mark, Quick Attack movement and follow-up custody.','Pure and read-only native mark evidence exists; no current corrected attack/mark writer.'),
'F005':('PsyduckHeadacheProposal.java','Separate exact incoming confusion/mitigation direction; new Reedlock field geometry is not a grant.','Design proposal only; effect and coefficients await review.'),
'F007':('RootBondPolicy.java','Exact Abra/Mage reviewed design route and independent native target/movement authority.','No root-specific reviewed native writer; derive exact design without generic Mage alias.'),
'F008':('BergmiteGlacialRecovery.java','Actual positive hostile loss, independently witnessed glacial climate and exact owner capped recovery.','Heal amount/window/cooldown not ratified.'),
'F009':('BuizelTidePursuit.java','Actual native wading start, independently traced loaded swept water corridor, first visible hostile, exact server reposition+readback.','Private numeric knobs and no native movement writer.'),
'F010':('ChinglingHelpingHand.java','Actual consenting party roster and recipient one-use original offensive hit/effect.','Duration/radius/multiplier unratified; independent party consent and outgoing write source missing.'),
'F011':('CleffaCuteCharm.java','Exact radial visible hostile cohort, own direct incoming hostile source, one strongest-only mitigation lane.','Numeric mitigation/radius/lifetime/CD unratified.'),
'F012':('FrillishHex.java','Verified own Abyssal Sting poison instance and exact positive independent Hex hit.','Actual poison predecessor and coefficient unavailable.'),
'F013':('NativeHoothootDreamEater.java','Exact actual sleep instance and original Dream Eater hit, positive direct HP loss, exact caster missing-HP heal.','Native readback adapter exists; sleep/attack issuer and numeric lifesteal review absent.'),
'F025':('SphealPackShelter.java','Actual consenting party + own/verified Roll endpoint and exclusive native 6% noncaster guard.','Reviewed 7t cast/280t cooldown/80t radius3 available; corrected party+incoming writer needed.'),
'F026':('SquirtleTorrent.java','Actual positive settled hostile loss or Shell Brace prevention, then true Water Jet hit.','Exact native predecessor and consumed charge authority missing.'),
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
    return {'schema':'ORIGINS-CORRECTED-ROOT-HELD-EFFECTS-AUDIT-V1','canonicalRootSha':sha256(data).hexdigest(),'schedulerSha':sha256(scheduler.encode()).hexdigest(),'factorySha':sha256(factories.encode()).hexdigest(),'typedEnum':len(skills),'selectableCandidates':sum(len(x['selectable']) for x in roster.values()),'rootsWithSelectables':90-len(held),'heldByRole':dict(sorted(Counter(x['role'] for x in reviews.values()).items())),'held':reviews,'nextReviewedNativeCandidate':['F025','F004','F013'],'runtimeMounted':False,'authenticatedClientTest':False}
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path);a=p.parse_args()
    raw=json.dumps(audit(),indent=2,sort_keys=True)+'\n'
    if a.out:a.out.write_text(raw)
    else:print(raw,end='')
