"""Read-only idealized scheduling of current paid Moltres inputs from the
exact detached F075 baseline. No new recipes/XP/native issuance."""
from pathlib import Path
from hashlib import sha256
import json
HERE=Path(__file__).parent
def simulate(tier=0,gear_cycle=0):
 assert tier in (0,1,2)
 xp=36;practice=2;smith=2;copper=2;wear=8;q1=0;gathers=workshop=repairs=gear=0;trace=[]
 for cycle in range(1,50):
  while wear>=3:wear-=3;copper+=1;gathers+=1
  if xp>=272 and q1>=1 and copper>=5 and practice>=3 and smith>=3:
   copper-=5;workshop+=3;xp+=16;practice+=1;smith+=2
   return dict(gathers=gathers,paidWorkshop=workshop,repairs=repairs,gearTitles=gear,finalXp=xp,copperAfterSignatureFrame=copper,q1Reserve=q1,signatureQ3Fitting=1,signatureQ3Rivet=1,trace=trace)
  if q1==0 and copper>=6:q1=1;copper-=3;workshop+=2;xp+=12;practice+=1;smith+=1
  grade=3 if practice>=3 and smith>=3 else 2 if practice>=1 and smith>=1 else 1
  assert copper>=3
  copper-=3;workshop+=2;xp+=16 if grade==3 else 14 if grade==2 else 12;practice+=1;smith+=1
  if cycle==gear_cycle:
   assert tier and grade==3 and q1 and copper>=3*tier+3 and (tier==1 or xp>=80)
   copper-=3*tier;workshop+=2*tier;xp+=16*tier;practice+=tier;smith+=tier
   xp+=6*tier;gear+=1
  wear=wear+10 if grade==1 else 12;repairs+=1
  trace.append(dict(cycle=cycle,grade=grade,xp=xp,copper=copper,wear=wear,paidWorkshop=workshop,gearTitles=gear))
 raise AssertionError('no feasible modeled route')
def main():
 path=HERE/'stage33_basic_craft_native_index.json';raw=path.read_bytes();recipes={r['identity']:r for r in json.loads(raw)['rows']}
 identities=['origins_equipment:moltres/ashford_forge_helm','origins_equipment:moltres/blackglass_trail_helm']
 refs=[]
 for n,ident in enumerate(identities,1):
  r=recipes[ident];assert (r['realm'],r['profession'],r['frame'],r['frameCount'],r['tier'],r['commonCount'],r['reserves'])==('Moltres','Artisan','cistern_fitting',n,n,n+1,{'blackglass_copper':3,'cistern_fitting_q1':1})
  refs.append(r)
 base=simulate();assert (base['gathers'],base['paidWorkshop'],base['repairs'],base['finalXp'])==(62,35,15,302)
 first=simulate(1,9);second=simulate(2,13)
 assert (first['gathers'],first['paidWorkshop'],first['repairs'],first['finalXp'],first['copperAfterSignatureFrame'])==(54,33,13,292,6)
 assert (second['gathers'],second['paidWorkshop'],second['repairs'],second['finalXp'],second['copperAfterSignatureFrame'])==(54,35,13,314,3)
 print(json.dumps(dict(recipeIndexSha256=sha256(raw).hexdigest(),baselineVerifiedCountsModel=base,alternatives=[dict(recipe=refs[0],model=first),dict(recipe=refs[1],model=second)],nativeAlternativesTested=False,noActiveChanges=True),indent=2))
if __name__=='__main__':main()
