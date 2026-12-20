"""Galespine grazing lee and lower wetland margin, nearer existing level lane."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
from survey_regional_hunt_beds import survey,load,ROSTER,require
PINS={'f2d84f4dce5baeb78a98acaaec41625627dca80c177b56e910c5932e2d510635','16dd9bdbaa58f43ae5da5558f3942b3206d494843eb75b7b7e02d55c776505b0'}
SITES=(
 ('F048','Zapdos','Mareep',7,'passive',(2265,145,-588),(-1,0),(2227,-626,2303,-549),{'moss_block'},'Galespine natural grazing shoulder, off polished road'),
 ('F039','Zapdos','Croagunk',7,'aggressive',(2330,114,-209),(1,1),(2292,-247,2368,-171),{'clay','moss_block'},'Lower lee clay margin; moisture/actual native behavior unresolved'),
)
def main(a):
 pin=sha256(a.terrain.read_bytes()).hexdigest();require(pin in PINS,'wrong exact native meadow')
 raw=a.roster.read_bytes();require(sha256(raw).hexdigest()==ROSTER,'wrong exact cohort proposals')
 rows=json.loads(raw)['cohorts'];results=[]
 with ZipFile(a.terrain) as z:
  for site in SITES:
   f,r,s,l,t,*_=site
   row=next(x for x in rows if x['family']==f and x['realm']==r)
   require((row['species'],row['level'],row['temperament'])==('cobblemon:'+s.lower(),l,t),'wrong proposal')
   _,worlds=load((z,),site[7]);results.append(survey(worlds[z],site))
 print(json.dumps({'geometry':pin,'sitedCandidates':results,'nativeSpawnEnabled':False},indent=2,sort_keys=True))
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('terrain',type=Path);p.add_argument('roster',type=Path);main(p.parse_args())
