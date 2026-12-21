"""Exact candidate mid/late native support/retreat/eye witness; not a mount."""
from verify_acreage_cohort import *
MID='6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44'
LATE='3c8d901c3c45a84b3dc85eed9d75e48393153c425db2da2b8d1e697e6a7806c0'
FINAL='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
MID_REVIEW='5e8a186e775d0401d5d58afe7366c3957c06ba66830b4e9c5e534dd2a2639dfd'
LATE_REVIEW='3e47c2c24c477945926701899a313dd6d102376f08c9a70d56975844a7ed671c'
# Only these native non-colliding foot plants are allowed; all bed and eye
# rays still require actual exact air, and raw names must survive unchanged.
FOOT={'minecraft:air','minecraft:fern','minecraft:short_grass'}
def foot(cells,source,p):
 x,y,z=p
 support=source((x,y-1,z))['Name']
 need(support not in FOOT|{'minecraft:water','minecraft:lava','minecraft:powder_snow','minecraft:cave_air','minecraft:void_air'},'non-solid retreat support')
 for q,m in [((x,y-1,z),support),((x,y,z),source((x,y,z))['Name']),((x,y+1,z),'minecraft:air'),((x,y+2,z),source((x,y+2,z))['Name'])]:
  if q==(x,y,z):need(m in FOOT,'non-passable exact retreat foot')
  need(cells.get(q,m)==m,'contradictory native retreat cell');cells[q]=m
def verify_compound(mid,midreview,late,latereview,catalog,final=None):
 for p,h in ((mid,MID),(midreview,MID_REVIEW),(late,LATE),(latereview,LATE_REVIEW),(catalog,CAT)):
  need(digest(p.read_bytes())==h,'wrong exact source '+p.name)
 registry={r['id']:r for r in json.loads(catalog.read_bytes())['registry']}
 out=[];plants=[]
 if final is not None:need(digest(final.read_bytes())==FINAL,'wrong exact final independently composed successor')
 with ZipFile(final if final is not None else late) as finalzip:
  final=geom(finalzip)
  for tier,review,source,key,pin in (('mid',midreview,mid,'realms',MID),('late',latereview,late,'groups',LATE)):
   d=json.loads(review.read_bytes());need(d['candidate']==pin,'wrong exact authored candidate')
   with ZipFile(source) as sourcezip:
    old=geom(sourcezip)
    for name,g in d[key].items():
     realm=g.get('realm',name.title());group=g.get('name',name)
     for x in g['beds']:
      f,sp,l=x['family'],x['species'],x['level']
      need(registry[f]['species']==sp and realm in registry[f]['realms'],'wrong canonical species realm')
      need(l in (range(4,7) if tier=='mid' else range(7,10)),'wrong ecological tier')
      b=tuple(x['bed']);o=tuple(x['observer']);cells={}
      rad=x.get('bedRadius',2);need(rad in (1,2) and x['bedClearance']==4,'wrong dry bed extent')
      for a in range(b[0]-rad,b[0]+rad+1):
       for c in range(b[2]-rad,b[2]+rad+1):
        tread(cells,(a,b[1],c,'minecraft:'+x['bedSupport']))
        cells[(a,b[1]+3,c)]='minecraft:air'
      for path in (x['retreatA'],x['retreatB']):
       need(tuple(path[0])==o and len(path)>=13,'missing independent retreat')
       for p in path:foot(cells,old[0],p)
       need(all(abs(a[0]-c[0])+abs(a[2]-c[2])==1 and abs(a[1]-c[1])<=1 for a,c in zip(path,path[1:])),'non-cardinal native retreat')
      need(not(set(map(tuple,x['retreatA'][1:]))&set(map(tuple,x['retreatB'][1:]))),'overlapping native retreats')
      need(dist(b,o)>=7.5,'observer inside bed')
      add_rays(cells,sense(o,b)[1])
      result=row(old,final,pin,group.lower().replace(' ','-')+'-'+sp.lower(),f,'cobblemon:'+sp.lower(),realm,l,b,o,cells)
      need(result['insertionEnvelopeComplete'],'missing insertion envelope')
      result.update(regionSha=digest(finalzip.read(result['nativeRegion'])),tier=tier,review=registry[f]['approval'],bedRadius=rad,bedClearance=4,dualDryRetreats=[len(x['retreatA'])-1,len(x['retreatB'])-1])
      out.append(result)
      for p,m in sorted(cells.items()):
       if m in FOOT-{'minecraft:air'}:plants.append([result['site'],list(p),m])
 need(len(out)==24 and len({x['site'] for x in out})==24,'wrong new habitat cohort')
 need(all(sum(x['realm']==realm and x['tier']==tier for x in out)==4 for realm in ('Articuno','Zapdos','Moltres') for tier in ('mid','late')),'unequal habitat cohort')
 return dict(archive=FINAL if final is not None else LATE,midSource=MID,lateSource=LATE,newPhysicalBeds=24,protectedRawCells=sum(r['uniqueCells'] for r in out),completeInsertionEnvelopes=24,exactRetreatFootPlants=plants,rows=out,runtimeApproved=False,visualApproval=False,ratesApproved=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('mid','midreview','late','latereview','catalog'):p.add_argument(n,type=Path)
 p.add_argument('--final',type=Path)
 print(json.dumps(verify_compound(**vars(p.parse_args())),indent=2))
