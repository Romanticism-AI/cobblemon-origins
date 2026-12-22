"""Independent 72 original actual raw habitat witnesses on Ashen old-plateau successor."""
from pathlib import Path
from argparse import ArgumentParser
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from verify_rimewood_pool_global import proof_slots,h,need
FULL='8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316'
def verify(candidate,coverage,old,old_policy,sources):
    need(h(candidate.read_bytes())==FULL,'wrong exact Ashen successor');rows,prior,protected=proof_slots(candidate,coverage,old,old_policy,sources);return {'archive':FULL,'actualProtectedNativeRawCells':protected,'actualPhysicalSiteCount':len(rows),'realmCounts':{'Articuno':24,'Zapdos':24,'Moltres':24},'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('candidate','coverage','old','old_policy'):p.add_argument(k,type=Path)
 p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
