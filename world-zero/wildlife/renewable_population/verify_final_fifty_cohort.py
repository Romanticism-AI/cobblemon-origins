"""Explicit 50-bed merged-map proposal; old 14 policy and ledger are not migrated."""
from pathlib import Path
from argparse import ArgumentParser
import json
import verify_acreage_cohort as prior
from verify_mid_late_cohort import verify_compound,FINAL
def verify(old,starter,starter_review,mid,midreview,late,latereview,final,catalog,old_policy):
    prior.need(prior.digest(final.read_bytes())==FINAL,'wrong exact final merged archive')
    first=prior.verify(old,starter,starter_review,final,catalog,old_policy,separate_final=FINAL)
    rest=verify_compound(mid,midreview,late,latereview,catalog,final=final)
    rows=first['rows']+rest['rows']
    prior.need(len(rows)==50 and len({r['site'] for r in rows})==50 and all(r['insertionEnvelopeComplete'] for r in rows),'missing independent reviewed bed')
    return dict(archive=FINAL,previous=prior.OLD,physicalBeds=50,completeInsertionEnvelopes=50,
        rawProtectedCells=sum(r['uniqueCells'] for r in rows),starterAndOld=26,midLate=24,
        exactRetreatFootPlants=rest['exactRetreatFootPlants'],rows=rows,runtimeApproved=False,migration=False,ratesApproved=False,visualApproval=False)
def candidate(proof,old_policy,catalog):
    prior.need(proof['archive']==FINAL and proof['physicalBeds']==50,'wrong exact geometry proof')
    old={r['site']:r for r in json.loads(old_policy.read_bytes())['slots']}
    registry={r['id']:r for r in json.loads(catalog.read_bytes())['registry']}
    early={'F001':(500,850),'F002':(650,1000),'F004':(600,900),'F006':(500,800)}
    rows=[]
    for r in proof['rows']:
        before=old.get(r['site']);tier=r.get('tier','starter')
        if before:lo,hi=before['cooldownMinTicks'],before['cooldownMaxTicks']
        elif tier=='starter':lo,hi=early[r['family']]
        elif tier=='mid':lo,hi=({4:(700,1150),5:(800,1300),6:(900,1450)}[r['level']])
        else:lo,hi=({7:(1000,1600),8:(1150,1800),9:(1300,2000)}[r['level']])
        rows.append(dict(slot=r['site']+'/bed-01',site=r['site'],family=r['family'],species=r['species'],realm=r['realm'],level=r['level'],
           region=r['regionSha'],witness=r['cellWitness'],cooldownMinTicks=lo,cooldownMaxTicks=hi,dayWindow=before['dayWindow'] if before else 'any',
           speciesDesignApproval=registry[r['family']]['approval'],
           requiredRegionalMilestoneLevel=6 if r['level']>=7 else 3 if r['level']>=4 else 0,
           regionalProgressionProofRequired=True,previewOnlyUntilProved=True,proposalOnly=True))
    return dict(schema='origins-renewable-fifty-geometry-candidate-v1',archive=FINAL,geometryOnly=True,
       previous=prior.OLD,previousPolicy=prior.OLD_POLICY,ratesApproved=False,nativeHostApproved=False,migration=False,slots=rows)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('old','starter','starter_review','mid','midreview','late','latereview','final','catalog','old_policy'):p.add_argument(n,type=Path)
    p.add_argument('--candidate-policy',type=Path)
    a=vars(p.parse_args());output=a.pop('candidate_policy');proof=verify(**a)
    if output:output.write_text(json.dumps(candidate(proof,a['old_policy'],a['catalog']),indent=2)+'\n')
    print(json.dumps(proof,indent=2))
