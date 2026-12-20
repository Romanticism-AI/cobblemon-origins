"""Exact physically authored optional site decisions against frozen primary cohorts."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from collections import Counter
import json,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'atlas'),str(WORLD/'qa'),str(WORLD/'continental'),str(WORLD/'platform')]
from hunt_cohort_placement import compile_plan
from realm_access_atlas import supported,owners,bounded_read
from realm_access_atlas import REGION
PIN='67f3544f3a513d20c4327003d46a7d7f1bc37ce93d986055897421634106a199'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
# Exact prior reviewed geometry proposals, not a new primary roster.
CANDIDATES=(
 ('Articuno','F022',5,'Tinefall Lee',(-2110,103,-1393)),
 ('Articuno','F015',9,'Rimeveil Grotto',(-959,146,-2450)),
 ('Zapdos','F039',7,'Fulgar Clay Lee',(2330,114,-209)),
 ('Zapdos','F048',7,'Galespine Grazing Lee',(2265,145,-588)),
 ('Zapdos','F056',5,'Brackenwake Hollow',(2334,95,811)),
 ('Moltres','F070',3,'Cinderthread Wash',(-1648,84,880)),
 ('Moltres','F072',8,'Slatejaw Gully',(-774,133,2289)),
 ('Moltres','F076',7,'Cindervein Scree',(-1111,137,2327)),
)
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(p):return sha256(p.read_bytes()).hexdigest()
def audit(catalog,world,mask):
    need(sha(world)==PIN and sha(mask)==MASK,'wrong exact terrain/reserve')
    plan=compile_plan(catalog)
    primary={(r['realm'],r['family']):r for r in plan['cohorts']}
    owned,_=owners(bounded_read(mask));seen=set();sites=[]
    with ZipFile(world) as z:
        for realm,f,level,name,feet in CANDIDATES:
            key=(realm,f);p=primary.get(key)
            need(p and key not in seen,'invalid or repeated candidate family');seen.add(key)
            x,y,zz=feet;rx,rz=x//512,zz//512
            region=f'region/r.{rx}.{rz}.mca'
            need(REGION.fullmatch(region) and supported(z.read(region),rx,rz,feet),'Invalid exact dry native bed '+name)
            rows=owned.get((x//16,zz//16),{}).get(realm.lower())
            need(rows and rows[zz%16]&(1<<(x%16)),'Outside exact realm reserve '+name)
            for s in sites:
                u,v,w=s['bed'];need(abs(x-u)+abs(zz-w)>=12,'Overlapping candidate territory')
            status='alternate_band_hold' if p['level']!=level else ('replacement_of_rejected_site_proposal_only' if p['source']=='rejected_prior_site' else 'primary_level_matches_not_approved')
            sites.append({'realm':realm,'family':f,'species':p['species'],'candidateName':name,'candidateLevel':level,'bed':feet,
                'primaryLevel':p['level'],'primaryDistrict':p['district'],'primaryStatus':p['source'],'designAuthority':p['designAuthority'],
                'reviewStatus':status,'requiresIndividualHabitatAndNativeApproval':True,'nativeSpawnApproved':False,
                'primaryPlacementOverwritten':False})
    return {'schema':'origins/physical-hunt-alternative-audit/1','world':PIN,'exactPrimaryPairs':len(primary),
        'candidatePhysicalBeds':len(sites),'candidateCountsByRealm':dict(Counter(s['realm'] for s in sites)),
        'alternateLevelHolds':sum(s['reviewStatus']=='alternate_band_hold' for s in sites),
        'actualSpawns':0,'sites':sites}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','world','mask','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();r=audit(a.catalog.read_bytes(),a.world,a.mask)
    with a.out.open('x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
