"""Separate exact current-roster source replay; leaves historical ROSTER pin untouched."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
from survey_galespine_progression_hunts import SITES
from survey_regional_hunt_beds import survey,load,require

GEOMETRY='f2d84f4dce5baeb78a98acaaec41625627dca80c177b56e910c5932e2d510635'
ROSTER='ba576c7eac98f53b11852e329511a0ee56b25de172a9e8f28891d66ae267057c'
def sha(raw):return sha256(raw).hexdigest()

def replay(terrain,roster):
    require(sha(terrain.read_bytes())==GEOMETRY,'exact Galespine meadow')
    raw=roster.read_bytes();require(sha(raw)==ROSTER,'exact current placement report')
    rows=json.loads(raw)['cohorts'];results=[]
    with ZipFile(terrain) as z:
        for site in SITES:
            family,realm,species,level,temperament,*_=site
            matches=[x for x in rows if (x['family'],x['realm'])==(family,realm)]
            require(len(matches)==1,'missing or duplicate exact cohort')
            r=matches[0]
            require((r['species'],r['level'],r['temperament'],r['district'],r['actualSpawnApproved'])==
                    ('cobblemon:'+species.lower(),level,temperament,'Thunderhead Divide',False),
                    'cohort identity, level, behavior or authority changed')
            _,worlds=load((z,),site[7]);results.append(survey(worlds[z],site))
    # Same geometry schema is consumed by the original shelter builder; exact
    # final archive hash must independently match before a historical claim.
    return {'geometry':GEOMETRY,'sitedCandidates':results,'nativeSpawnEnabled':False,'currentRosterSha256':ROSTER}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('terrain',type=Path);p.add_argument('roster',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    with a.out.open('x') as f:json.dump(replay(a.terrain,a.roster),f,indent=2,sort_keys=True);f.write('\n')
