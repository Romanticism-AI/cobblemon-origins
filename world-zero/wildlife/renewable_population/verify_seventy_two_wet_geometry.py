"""Independent 72 physical site raw witnesses and full wet native home route census, OFF."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from math import dist
import json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/p) for p in ('','platform','continental','moltres','wildlife','qa','economy')]
from verify_acreage_cohort import old_sites,geom,row,tread,add_rays,sense,digest,need,OLD,OLD_POLICY,CAT
from verify_mid_late_cohort import foot
from verify_wet_mid_hunts_review import Graph
FINAL='6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba'
OLD_FIFTY='1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296'
OLD_PROOF='1eb63fb62b4b170fda919c7c5b729775a10ec346220fee1a4415ea9723024f2b'
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
SOURCES=(
 ('starter','056d809995c00fcaee8ac32b305ee009255639e3af69a48b84d49e502faa57af','threeRealmStarterHuntAcreage',None,12),
 ('mid','6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44','threeRealmMidHuntLandforms','realms',12),
 ('late','3c8d901c3c45a84b3dc85eed9d75e48393153c425db2da2b8d1e697e6a7806c0','threeRealmLateHuntTerraces','groups',12),
 ('capacity','4518276a81a15d1e2618e22c081e871df8308c04a77d02eef5c419d86f4c819d','twoRealmMidHuntCapacity','groups',8),
 ('fans','c5414de1da6ee1f592832a7eb12ab9644e2281ba3ce154ad669d86e8a363059a','cinderlineFulgarHuntFans','realms',8),
 ('moraine','97956364de151b92baf91f6f20320037b8b2b6fa3756aa96215650f7de36a318','moraineSnowmeltFan','realms',3),
 ('artlate','7d4ba033750fbd9d198822331eadbead54bad024e8c07849b6ac8548d8784756','articunoLateHuntCapacity','groups',3),
)
def tier(lv):return 0 if lv<=3 else 3 if lv<=6 else 6
def verify(final,old,old_policy,fifty_policy,catalog,signed,old_fifty_proof,sources):
 for p,h in ((final,FINAL),(old,OLD),(old_policy,OLD_POLICY),(fifty_policy,OLD_FIFTY),(catalog,CAT),(signed,SIGNED),(old_fifty_proof,OLD_PROOF)):
  need(digest(p.read_bytes())==h,'wrong exact source '+p.name)
 proof=json.loads(old_fifty_proof.read_bytes());need(proof['physicalBeds']==50 and proof['archive']=='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e','wrong previous fifty receipt')
 old_receipt={r['site']:r for r in proof['rows']};prev={r['family']:r for r in json.loads(old_policy.read_bytes())['slots']};policy={r['site']:r for r in json.loads(fifty_policy.read_bytes())['slots']}
 registry={r['id']:r for r in json.loads(catalog.read_bytes())['registry']};out=[];cells_union=set()
 with ZipFile(final) as fz:
  finalread=geom(fz)
  with ZipFile(old) as oz:
   before=geom(oz)
   for family,x in old_sites().items():
    q=prev[family];r=row(before,finalread,OLD,q['site'],family,q['species'],q['realm'],q['level'],x['bed'],x['observer'],x['cells'])
    r.update(tier='legacy',requiredRegionalMilestoneLevel=tier(r['level']));out.append(r);cells_union.update(x['cells'])
  need(len(out)==14,'legacy roster mismatch')
  for (label,pin,key,sub,count),sourcepath in zip(SOURCES,sources,strict=True):
   need(digest(sourcepath.read_bytes())==pin,'wrong payload '+label)
   with ZipFile(sourcepath) as z:
    before=geom(z);receipt=json.loads(z.read('geometry-receipt.json'))['composition'][key];groups=receipt[sub] if sub else receipt;found=0
    for name,g in groups.items():
     realm=g.get('realm',name.title());group=g.get('name',name)
     for x in g['beds']:
      family,sp,lv=x['family'],x['species'],x['level'];rec=registry[family]
      need(rec['species']==sp and realm in rec['realms'],'canonical species/realm mismatch')
      b=tuple(x['bed']);o=tuple(x['observer']);cells={};rad=x.get('bedRadius',1 if label=='starter' else 2)
      need(rad in (1,2),'wrong native radius')
      for X in range(b[0]-rad,b[0]+rad+1):
       for Z in range(b[2]-rad,b[2]+rad+1):
        tread(cells,(X,b[1],Z,'minecraft:'+x['bedSupport']))
        if label!='starter':cells[X,b[1]+3,Z]='minecraft:air'
      for path in (x['retreatA'],x['retreatB']):
       need(tuple(path[0])==o and len(path)>=10,'bad retreat')
       for p in path:
        if label=='starter':
         a,y,c=p;tread(cells,(*p,before[0]((a,y-1,c))['Name']))
        else:foot(cells,before[0],p)
       need(all(abs(a[0]-b0[0])+abs(a[2]-b0[2])==1 and abs(a[1]-b0[1])<=1 for a,b0 in zip(path,path[1:])),'invalid retreat edge')
      need(set(map(tuple,x['retreatA'][1:])).isdisjoint(map(tuple,x['retreatB'][1:])),'aliased retreat')
      add_rays(cells,sense(o,b)[1]);need(dist(b,o)>=6.5,'observer inside landing')
      site=x.get('slot',group.lower().replace(' ','-')+'-'+sp.lower())
      r=row(before,finalread,pin,site,family,'cobblemon:'+sp.lower(),realm,lv,b,o,cells)
      r.update(tier=label,bedRadius=rad,bedClearance=3 if label=='starter' else 4,dualDryRetreats=[len(x['retreatA'])-1,len(x['retreatB'])-1],requiredRegionalMilestoneLevel=tier(lv))
      out.append(r);cells_union.update(cells);found+=1
    need(found==count,'incorrect source count '+label)
  need(len(out)==72 and len({r['site'] for r in out})==72 and len({tuple(r['bed']) for r in out})==72,'duplicate or missing physical slot')
  need(Counter(r['realm'] for r in out)==Counter({'Articuno':24,'Zapdos':24,'Moltres':24}),'unequal realm census')
  need(all(r['insertionEnvelopeComplete'] for r in out),'incomplete native +/-8 insertion envelope')
  for r in out[:50]:
   e=old_receipt[r['site']];q=policy[r['site']]
   need((r['family'],r['species'],r['realm'],r['level'],list(r['bed']),list(r['observer']),r['cellWitness'],r['uniqueCells'])==(e['family'],e['species'],e['realm'],e['level'],e['bed'],e['observer'],e['cellWitness'],e['uniqueCells']),'old fifty witness differs '+r['site'])
   need(q['witness']==r['cellWitness'],'old policy raw witness differs')
   need((q['family'],q['species'],q['realm'],q['level'],q['requiredRegionalMilestoneLevel'])==(r['family'],r['species'],r['realm'],r['level'],r['requiredRegionalMilestoneLevel']),'old policy scope differs')
  for r in out:
   r['regionSha']=digest(fz.read(r['nativeRegion']));r['requiredIndividualCharacterLevel']=r['level'];r['regionalProgressionProofRequired']=True;r['previewOnlyUntilProved']=True;r['geometryOnly']=True
 # Require actual current wet-aware route reachability of every bed and observer.
 waypoints=json.loads(signed.read_bytes())['candidateWaypoints'];g=Graph(final)
 for realm in ('Articuno','Zapdos','Moltres'):
  rr=[r for r in out if r['realm']==realm];home=next(tuple(w['feet']) for w in waypoints if w['realm']==realm.lower() and w['category']=='sanctuary')
  targets={tuple(r[k]) for r in rr for k in ('bed','observer')};d=g.distances(home,targets)
  for r in rr:r['homeToBed']=d[tuple(r['bed'])];r['homeToObserver']=d[tuple(r['observer'])]
 levels={realm:{str(l):sum(r['realm']==realm and r['level']==l for r in out) for l in range(1,10)} for realm in ('Articuno','Zapdos','Moltres')}
 return dict(archive=FINAL,physicalBeds=72,completeNativeInsertionEnvelopes=72,byRealm=dict(Counter(r['realm'] for r in out)),levelDistribution=levels,priorFiftyWitnessesExact=50,additionalPhysicalSites=22,rawProtectedCellOccurrences=sum(r['uniqueCells'] for r in out),uniqueProtectedCells=len(cells_union),all72HomeRoutesProved=True,rows=out,nativeActivated=False,stage33AuthorityRepinned=False,ratesApproved=False,runtimeApproved=False,visualApproval=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('final','old','old_policy','fifty_policy','catalog','signed','old_fifty_proof'):p.add_argument(k,type=Path)
 p.add_argument('sources',type=Path,nargs=7)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
